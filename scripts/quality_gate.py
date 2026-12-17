#!/usr/bin/env python3
"""CareerGraph AI repository quality gate (RM-07).

Checks the published repository content: private data, approved claims, links,
and the integrity of the PDF documents. It does NOT test the CareerGraph AI
product, its AI outputs or its workflows, which run outside this repository.

Python standard library only. Requires Python 3.12 or newer.

Usage:
    python3 -I scripts/quality_gate.py [--root PATH]

Exit codes:
    0  every mandatory check passed
    1  at least one mandatory check failed or was inconclusive
    2  environment error (unsupported Python version, unreadable root)
"""

from __future__ import annotations

import sys

MIN_PYTHON = (3, 12)
if sys.version_info < MIN_PYTHON:
    print(
        f"ENVIRONMENT ERROR: Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer is required; "
        f"found {sys.version.split()[0]}.",
        file=sys.stderr,
    )
    sys.exit(2)

import argparse
import base64
import json
import os
import platform
import re
import subprocess
import zlib
from dataclasses import dataclass, field
from pathlib import Path

PASS, FAIL, INCONCLUSIVE = "PASS", "FAIL", "INCONCLUSIVE"

# --------------------------------------------------------------------------
# Requirements. Every check names the requirement it enforces and its source.
# --------------------------------------------------------------------------

README = "README.md"

# Documents the README publishes (Project Documentation table).
EXPECTED_PDFS = [
    "prompts/operating-instructions.pdf",
    "docs/setup-guide.pdf",
    "evaluation/test-results.pdf",
    "data/crm-schema.pdf",
    "agents/scheduled-agent-instructions.pdf",
    "assets/screenshots/synthetic-crm-demo.pdf",
]

# QG-20: approved disclosures that must stay in the README (claims register IDs).
REQUIRED_DISCLOSURES = [
    ("CG-02", "Functional MVP (provisional)"),
    ("CG-02, CG-07", "self-reported test run"),
    ("CG-06, CG-07", "have not been independently reproduced"),
    ("CG-04, R-2", "recurring scheduled execution has not been verified"),
    ("FD-02", "not production-ready"),
    ("CG-04, R-2", "scheduled agent workflows are configured but not yet verified over time"),
    ("CG-04", "Claude scheduled workflows (configured; recurring execution not yet verified)"),
    ("CG-07", "not independently audited performance benchmarks"),
    ("CG-09", "No outreach messages were sent during the initial reported validation test"),
    ("CG-09", "Human approval before external communications"),
    ("CG-09", "No automatic LinkedIn outreach"),
]

# QG-21: claims the README must not make (FD-02). A phrase is allowed only when
# immediately preceded by "not " (for example "not production-ready").
PROHIBITED_CLAIMS = [
    "production-ready",
    "production ready",
    "independently validated",
    "independently verified",
    "fully automated",
    "guaranteed",
]

# QG-42: content each PDF must contain, so a linked document is the intended one
# and keeps its own disclosures.
PDF_CONTENT_ANCHORS = {
    "prompts/operating-instructions.pdf": ["Operating instructions"],
    "docs/setup-guide.pdf": ["Implementation playbook"],
    "evaluation/test-results.pdf": [
        "MVP validation report",
        "No independent rerun performed",
        "not independently audited",
    ],
    "data/crm-schema.pdf": ["CRM data model", "not a copy of the live workbook"],
    "agents/scheduled-agent-instructions.pdf": ["Scheduled agent specifications"],
    "assets/screenshots/synthetic-crm-demo.pdf": ["Synthetic CRM demonstration", "fictional"],
}

# QG-10 to QG-12: private-data and credential patterns.
PRIVATE_DATA_PATTERNS = {
    "email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
    "phone number": re.compile(r"(?<![\w.])(?:\+?1[\s.-])?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\w.])"),
    "LinkedIn profile URL": re.compile(r"linkedin\.com/in/[A-Za-z0-9_-]+", re.I),
    "Google Docs, Sheets or Drive link": re.compile(r"(?:docs|drive|sheets)\.google\.com/", re.I),
}
CREDENTIAL_PATTERNS = {
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "Anthropic or OpenAI key": re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "Slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    "private key block": re.compile("-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----"),
}

# Reviewed exceptions: (file, pattern name, exact match, reason).
ALLOWED_MATCHES = [
    (
        README,
        "LinkedIn profile URL",
        "linkedin.com/in/hbezverkov",
        "The author's own public profile link in the README Author section, published deliberately.",
    ),
]

TEXT_SUFFIXES = {".md", ".txt", ".yml", ".yaml", ".py", ".json", ".csv", ".toml", ".cfg", ".ini"}

# --------------------------------------------------------------------------
# Result reporting
# --------------------------------------------------------------------------


@dataclass
class Result:
    check_id: str
    requirement: str
    source: str
    expected: str
    observed: str
    status: str
    details: list[str] = field(default_factory=list)


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text)


# --------------------------------------------------------------------------
# PDF handling (standard library only)
# --------------------------------------------------------------------------

SUPPORTED_FILTERS = {"FlateDecode", "ASCII85Decode"}


class UnsupportedPdf(Exception):
    """The PDF uses a feature this gate cannot validate; never reported as PASS."""


def pdf_structure(data: bytes) -> list[str]:
    """Return structural problems; an empty list means the structure checks passed."""
    problems = []
    if not data.startswith(b"%PDF-"):
        problems.append("missing %PDF- header")
    if not data.rstrip().endswith(b"%%EOF"):
        problems.append("missing %%EOF trailer")
    match = re.search(rb"startxref\s+(\d+)\s+%%EOF\s*$", data)
    if not match:
        problems.append("missing startxref offset")
    else:
        offset = int(match.group(1))
        target = data[offset:offset + 20]
        if not (target.startswith(b"xref") or re.match(rb"\d+ \d+ obj", target)):
            problems.append(f"startxref offset {offset} does not point to a cross-reference section")
    if len(re.findall(rb"/Type\s*/Page(?!s)", data)) < 1:
        problems.append("no page objects")
    return problems


def _decode_stream(dictionary: bytes, raw: bytes) -> bytes:
    filters = re.findall(rb"/(\w+)", (re.search(rb"/Filter\s*(\[[^\]]*\]|/\w+)", dictionary) or [b"", b""])[1])
    for name in filters:
        name_text = name.decode("ascii", "replace")
        if name_text not in SUPPORTED_FILTERS:
            raise UnsupportedPdf(f"stream filter /{name_text} is not supported")
        if name_text == "ASCII85Decode":
            raw = base64.a85decode(raw.strip(), adobe=raw.strip().startswith(b"<~") or raw.strip().endswith(b"~>"))
        elif name_text == "FlateDecode":
            raw = zlib.decompress(raw)
    return raw


def _unescape(literal: bytes) -> str:
    out = bytearray()
    i = 0
    while i < len(literal):
        c = literal[i]
        if c == 0x5C and i + 1 < len(literal):  # backslash
            n = literal[i + 1]
            mapping = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12}
            if n in mapping:
                out.append(mapping[n])
                i += 2
            elif 0x30 <= n <= 0x37:
                digits = re.match(rb"[0-7]{1,3}", literal[i + 1:i + 4]).group(0)
                out.append(int(digits, 8) & 0xFF)
                i += 1 + len(digits)
            else:
                out.append(n)
                i += 2
        else:
            out.append(c)
            i += 1
    return out.decode("latin-1")


def pdf_text(data: bytes) -> list[str]:
    """Extract text strings shown with Tj and TJ from every content stream."""
    if re.search(rb"/Encrypt\b", data):
        raise UnsupportedPdf("encrypted PDF")
    strings: list[str] = []
    for match in re.finditer(rb"<<((?:(?!>>).)*?)>>\s*stream\r?\n", data, re.S):
        start = match.end()
        end = data.find(b"endstream", start)
        if end < 0:
            raise ValueError("unterminated stream (file truncated or corrupt)")
        raw = data[start:end].rstrip(b"\r\n")
        dictionary = match.group(1)
        if re.search(rb"/Subtype\s*/Image", dictionary):
            continue
        try:
            content = _decode_stream(dictionary, raw)
        except UnsupportedPdf:
            raise
        except Exception as error:  # corrupt compressed data
            raise ValueError(f"stream could not be decoded: {error}") from error
        for literal in re.findall(rb"\(((?:[^()\\]|\\.)*)\)\s*Tj", content, re.S):
            strings.append(_unescape(literal))
        for array in re.findall(rb"\[((?:[^\]\\]|\\.)*)\]\s*TJ", content, re.S):
            parts = re.findall(rb"\(((?:[^()\\]|\\.)*)\)", array, re.S)
            strings.append("".join(_unescape(p) for p in parts))
    return [s for s in strings if s.strip()]


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------


def scan(text: str, patterns: dict[str, re.Pattern], file_label: str) -> list[str]:
    findings = []
    for name, pattern in patterns.items():
        for match in pattern.finditer(text):
            value = match.group(0)
            allowed = any(
                f == file_label and n == name and value.lower() == v.lower() for f, n, v, _ in ALLOWED_MATCHES
            )
            if not allowed:
                findings.append(f"{file_label}: {name} found ({value[:4]}… redacted)")
    return findings


def tracked_text_files(root: Path) -> list[Path]:
    files = []
    for path in sorted(root.rglob("*")):
        if ".git" in path.relative_to(root).parts or not path.is_file():
            continue
        if path.suffix.lower() in TEXT_SUFFIXES:
            files.append(path)
    return files


def run_checks(root: Path) -> list[Result]:
    results: list[Result] = []
    readme_path = root / README
    readme = readme_path.read_text(encoding="utf-8") if readme_path.is_file() else None
    readme_norm = normalise(readme) if readme is not None else ""

    # QG-01 README present
    results.append(Result(
        "QG-01", "The repository publishes a README describing the product and its disclosures",
        "Repository structure; claims register CG-01 to CG-09",
        "README.md exists and is readable UTF-8",
        "present" if readme is not None else "missing",
        PASS if readme is not None else FAIL,
    ))

    # QG-10 private data in README and other text files
    findings: list[str] = []
    for path in tracked_text_files(root):
        if path.relative_to(root).as_posix() == "scripts/quality_gate.py":
            continue  # holds the patterns themselves; covered by QG-12
        findings += scan(path.read_text(encoding="utf-8", errors="replace"), PRIVATE_DATA_PATTERNS,
                         path.relative_to(root).as_posix())
    results.append(Result(
        "QG-10", "No personal contact information in public files (except reviewed allow-list entries)",
        "README 'Responsible AI and Privacy'; docs/setup-guide.pdf 'Public release'",
        "0 email, phone, LinkedIn profile or Google Docs/Sheets/Drive matches in text files",
        f"{len(findings)} unallowed match(es)",
        PASS if not findings else FAIL,
        findings + ["not scanned: scripts/quality_gate.py (it defines these patterns); covered by QG-12"],
    ))

    # QG-12 credentials in every text file
    cred: list[str] = []
    for path in tracked_text_files(root):
        cred += scan(path.read_text(encoding="utf-8", errors="replace"), CREDENTIAL_PATTERNS,
                     path.relative_to(root).as_posix())
    results.append(Result(
        "QG-12", "No credentials or API keys in the repository",
        "README 'Responsible AI and Privacy'",
        "0 credential pattern matches in text files",
        f"{len(cred)} match(es)", PASS if not cred else FAIL, cred,
    ))

    # QG-20 required disclosures
    missing = [f"{ids}: \"{phrase}\" missing" for ids, phrase in REQUIRED_DISCLOSURES if phrase not in readme_norm]
    results.append(Result(
        "QG-20", "Approved maturity and validation disclosures stay in the README",
        "Claims register CG-02, CG-04, CG-06, CG-07, CG-09, R-1, R-2; FD-02",
        f"all {len(REQUIRED_DISCLOSURES)} phrases present",
        f"{len(REQUIRED_DISCLOSURES) - len(missing)} of {len(REQUIRED_DISCLOSURES)} present",
        PASS if readme is not None and not missing else FAIL, missing,
    ))

    # QG-21 prohibited claims
    hits = []
    lower = readme_norm.lower()
    for phrase in PROHIBITED_CLAIMS:
        for match in re.finditer(re.escape(phrase), lower):
            if not lower[max(0, match.start() - 4):match.start()] == "not ":
                hits.append(f"\"{phrase}\" at character {match.start()} without a preceding \"not\"")
    results.append(Result(
        "QG-21", "The README makes no production-readiness, independent-validation, full-automation or guarantee claim",
        "FD-02; claims register section 7",
        "0 prohibited phrases without negation", f"{len(hits)} found",
        PASS if readme is not None and not hits else FAIL, hits,
    ))

    # QG-22 badge consistent with maturity sentence
    badge = re.search(r"badge/Status-([A-Za-z0-9_]+)-", readme or "")
    badge_label = badge.group(1).replace("_", " ") if badge else None
    maturity = re.search(r"\*\*Maturity: ([^*]+?)\.\*\*", readme_norm)
    maturity_label = maturity.group(1) if maturity else None
    consistent = bool(badge_label and maturity_label and maturity_label.startswith(badge_label))
    results.append(Result(
        "QG-22", "The status badge agrees with the maturity statement",
        "Claims register CG-02, R-1",
        "badge label is the start of the maturity label",
        f"badge={badge_label!r}, maturity={maturity_label!r}",
        PASS if consistent else FAIL,
    ))

    # QG-30 README links resolve
    broken = []
    links = re.findall(r"\]\(([^)\s]+)\)", readme or "")
    local = [l for l in links if not re.match(r"[a-z]+:", l) and not l.startswith("#")]
    for link in local:
        target = (root / link.split("#")[0]).resolve()
        if not target.is_file() or root.resolve() not in target.parents:
            broken.append(f"{link} does not resolve to a file in the repository")
    missing_docs = [p for p in EXPECTED_PDFS if p not in local]
    broken += [f"{p} is not linked from the README" for p in missing_docs]
    results.append(Result(
        "QG-30", "Every document the README links to exists, and every published document is linked",
        "README 'Project Documentation'",
        f"{len(local)} relative links resolve; all {len(EXPECTED_PDFS)} documents linked",
        f"{len(local) - sum(1 for b in broken if 'does not resolve' in b)} of {len(local)} resolve; "
        f"{len(EXPECTED_PDFS) - len(missing_docs)} of {len(EXPECTED_PDFS)} linked",
        PASS if readme is not None and not broken else FAIL, broken,
    ))

    # QG-40 to QG-42 and QG-11, per PDF
    structure_problems, extraction_problems, content_problems, pdf_private = [], [], [], []
    inconclusive = []
    extracted_counts = {}
    for rel in EXPECTED_PDFS:
        path = root / rel
        if not path.is_file():
            structure_problems.append(f"{rel}: file missing")
            continue
        data = path.read_bytes()
        for problem in pdf_structure(data):
            structure_problems.append(f"{rel}: {problem}")
        try:
            strings = pdf_text(data)
        except UnsupportedPdf as error:
            inconclusive.append(f"{rel}: {error}")
            continue
        except ValueError as error:
            extraction_problems.append(f"{rel}: {error}")
            continue
        extracted_counts[rel] = len(strings)
        if not strings:
            extraction_problems.append(f"{rel}: no text extracted (image-only or unsupported text encoding)")
            continue
        text = normalise(" ".join(strings))
        for anchor in PDF_CONTENT_ANCHORS.get(rel, []):
            if anchor not in text:
                content_problems.append(f"{rel}: expected text \"{anchor}\" not found")
        pdf_private += scan(text, PRIVATE_DATA_PATTERNS, rel) + scan(text, CREDENTIAL_PATTERNS, rel)

    results.append(Result(
        "QG-40", "Each published PDF is structurally intact (structural validation only)",
        "README 'Project Documentation'; evidence documents in evaluation/ and others",
        f"all {len(EXPECTED_PDFS)} PDFs: %PDF- header, %%EOF trailer, startxref, at least one page",
        f"{len(structure_problems)} problem(s)", PASS if not structure_problems else FAIL, structure_problems,
    ))
    extraction_status = FAIL if extraction_problems else (INCONCLUSIVE if inconclusive else PASS)
    results.append(Result(
        "QG-41", "Text can be extracted from every PDF (text extraction, supported encodings only)",
        "Needed for QG-11 and QG-42; detects image-only or corrupt replacements",
        "every content stream decodes (FlateDecode, ASCII85Decode) and each PDF yields text",
        "strings per PDF: " + ", ".join(f"{Path(k).name}={v}" for k, v in extracted_counts.items()),
        extraction_status, extraction_problems + inconclusive,
    ))
    content_status = FAIL if content_problems else (INCONCLUSIVE if inconclusive or extraction_problems else PASS)
    results.append(Result(
        "QG-42", "Each PDF is the intended document and keeps its own disclosures (content validation, anchors only)",
        "Claims register CG-06, CG-07; README 'Privacy and Data Governance'",
        f"{sum(len(v) for v in PDF_CONTENT_ANCHORS.values())} anchor phrases present",
        f"{len(content_problems)} missing", content_status,
        content_problems + ([f"not evaluated for {len(inconclusive) + len(extraction_problems)} PDF(s)"]
                            if inconclusive or extraction_problems else []),
    ))
    private_status = FAIL if pdf_private else (INCONCLUSIVE if inconclusive or extraction_problems else PASS)
    results.append(Result(
        "QG-11", "No personal contact information or credentials in PDF text",
        "README 'Responsible AI and Privacy'; docs/setup-guide.pdf 'Public release'",
        "0 matches in extracted PDF text", f"{len(pdf_private)} match(es)", private_status,
        pdf_private + ([f"not evaluated for {len(inconclusive) + len(extraction_problems)} PDF(s)"]
                       if inconclusive or extraction_problems else []),
    ))
    return sorted(results, key=lambda r: r.check_id)


# --------------------------------------------------------------------------
# Run metadata and output
# --------------------------------------------------------------------------


def commit_sha(root: Path) -> str:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if event_path and Path(event_path).is_file():
        try:
            event = json.loads(Path(event_path).read_text(encoding="utf-8"))
            head = event.get("pull_request", {}).get("head", {}).get("sha")
            if head:
                return f"{head} (pull request head; merge ref {os.environ.get('GITHUB_SHA', 'unknown')})"
        except (OSError, ValueError):
            pass
    if os.environ.get("GITHUB_SHA"):
        return os.environ["GITHUB_SHA"]
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown (not a git checkout)"


def main() -> int:
    parser = argparse.ArgumentParser(description="CareerGraph AI repository quality gate")
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        print(f"ENVIRONMENT ERROR: root {root} is not a directory", file=sys.stderr)
        return 2

    print("CareerGraph AI quality gate (repository and document checks; not product testing)")
    print(f"Python: {platform.python_version()} ({sys.executable})")
    print(f"Runner image: {os.environ.get('ImageOS', 'n/a')} {os.environ.get('ImageVersion', 'n/a')}")
    print(f"Commit: {commit_sha(root)}")
    print(f"Root: {root}")
    print()

    results = run_checks(root)
    for r in results:
        print(f"[{r.status}] {r.check_id}  {r.requirement}")
        print(f"    source:   {r.source}")
        print(f"    expected: {r.expected}")
        print(f"    observed: {r.observed}")
        for d in r.details:
            print(f"      - {d}")
    failed = [r for r in results if r.status != PASS]
    print()
    print(f"Summary: {len(results) - len(failed)} passed, "
          f"{sum(r.status == FAIL for r in results)} failed, "
          f"{sum(r.status == INCONCLUSIVE for r in results)} inconclusive, of {len(results)} mandatory checks.")
    print("A pass shows the repository's documents are intact, consistent and free of the listed patterns. "
          "It does not show production readiness, AI output accuracy or independent validation.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
