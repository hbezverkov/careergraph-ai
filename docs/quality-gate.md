# Quality gate

`scripts/quality_gate.py` checks this repository's published content on every pull request and every push to
`main` (`.github/workflows/quality.yml`). It checks documents and claims. **It does not test the CareerGraph AI
product.** The product's workflows run in Claude, Google Sheets and Google Drive, outside this repository, and are
validated by dated manual runs in `evaluation/`, labelled self-reported.

A passing gate does not establish production readiness, the accuracy of AI outputs, or independent validation of
the product.

## Run it

```
python3 -I scripts/quality_gate.py            # this repository
python3 -I scripts/quality_gate.py --root DIR # another copy
```

Python 3.12 or newer, standard library only, no network access. Exit code 0: every check passed. 1: at least one
check failed or was inconclusive. 2: environment error (for example Python older than 3.12).

## Checks

Every check is mandatory. A check that cannot be evaluated is reported as INCONCLUSIVE and fails the gate; nothing
is skipped silently.

| ID | Requirement | Source | Verification class |
| --- | --- | --- | --- |
| QG-01 | The README exists and is readable | Repository structure | Documentation |
| QG-10 | No personal contact information (email, phone, LinkedIn profile URL, Google Docs/Sheets/Drive link) in text files, except reviewed allow-list entries | README "Responsible AI and Privacy"; setup guide "Public release" | Security |
| QG-11 | No personal contact information or credentials in PDF text | Same | Security |
| QG-12 | No credentials or API keys in text files | README "Responsible AI and Privacy" | Security |
| QG-20 | The approved maturity and validation disclosures stay in the README | Claims register CG-02, CG-04, CG-06, CG-07, CG-09, R-1, R-2; FD-02 | Documentation |
| QG-21 | No production-readiness, independent-validation, full-automation or guarantee claim in the README | FD-02 | Documentation |
| QG-22 | The status badge agrees with the maturity statement | CG-02, R-1 | Documentation |
| QG-30 | Every README link resolves, and every published document is linked | README "Project Documentation" | Documentation |
| QG-40 | **PDF structural validation:** `%PDF-` header, `%%EOF` trailer, `startxref` pointing to a cross-reference section, at least one page object | Published documents | Documentation |
| QG-41 | **PDF text extraction:** every content stream decodes (no filter, FlateDecode or ASCII85Decode) and each PDF yields text | Needed by QG-11 and QG-42 | Documentation |
| QG-42 | **PDF content validation (anchors only):** each PDF contains its title and, where it has one, its own disclosure (for example "No independent rerun performed") | CG-06, CG-07; README "Privacy and Data Governance" | Documentation |

Reviewed allow-list (in the script, with its reason): the author's own LinkedIn profile link in the README Author
section. `scripts/quality_gate.py` is excluded from the QG-10 scan because it defines the patterns; QG-12 still
scans it.

## What the PDF checks do and do not cover

- Structural validation (QG-40) checks a few landmarks, not full conformance to the PDF standard.
- Text extraction (QG-41) supports unfiltered, FlateDecode and ASCII85Decode streams with `Tj` and `TJ` text
  operators, which is what the repository's ReportLab PDFs use. Encrypted PDFs, other filters (for example
  LZWDecode or DCTDecode) and fonts with custom encodings are **unsupported** and reported as INCONCLUSIVE, which
  fails the gate. A PDF with no extractable text fails.
- Content validation (QG-42) checks a small set of anchor phrases. It does not check that a document is correct,
  complete or current.

## Reproducibility

- The workflow uses `runs-on: ubuntu-26.04` and the runner's own `python3`; it does not use `actions/setup-python`.
  The runner label does **not** guarantee an immutable environment: GitHub updates the image (and its Python patch
  or minor version) without a change in this repository.
- Each run logs the runner image (`ImageOS`, `ImageVersion`), the Python version and the commit SHA, so a result
  can be tied to its environment.
- The script refuses to run on Python older than 3.12 (exit code 2), uses only the standard library, installs
  nothing and needs no network access.

## Limits

- Pattern scans catch common formats only; human review is still needed.
- Phrase checks enforce wording, not truth.
- The gate covers this repository only, not the product's accounts, Sheet, Drive or scheduled tasks.
