# CareerGraph AI

### Human-supervised agentic AI for career intelligence and relationship management

![Type](https://img.shields.io/badge/Type-Portfolio_Prototype-25364A?style=for-the-badge)
![Build](https://img.shields.io/badge/Build-Low--code_(Claude_%2B_Google_Workspace)-2E8B57?style=for-the-badge)
![Users](https://img.shields.io/badge/Users-Single_user_(creator)-64748B?style=for-the-badge)
![Oversight](https://img.shields.io/badge/Oversight-Human_approval_for_every_external_action-64748B?style=for-the-badge)

> CareerGraph AI turns a fragmented job search into a daily, reviewable workflow: agents research, score and draft; a person decides and acts.

## Status at a glance

| | |
|---|---|
| What it is | An independent AI product portfolio project and a working prototype that its creator uses for her own career transition |
| What it is not | Not a commercial product, SaaS platform or enterprise deployment. No external users, customers or revenue. Not autonomous |
| How it is built | Low-code: Claude scheduled agents, prompt-based operating rules, a Google Sheets CRM and Google Workspace connectors |
| Public contents | Documentation, schemas and synthetic examples only. No personal, recruiting or CRM data is published |
| Last README update | December 2026 |

## Problem

Career changers juggle manual research, scattered notes, repetitive outreach and inconsistent follow-up. The two failure modes that matter most are spam (too much, too generic) and inaccuracy (claims about yourself or others that are not supported by evidence).

## Product objective

Each day, surface a small number of high-fit people and roles, explain why each one matters with sources, draft short and truthful outreach, and keep relationships and follow-ups organized without duplicates. Nothing leaves the system without the owner's approval.

## Implemented capabilities

| Capability | What it does | Status |
|---|---|---|
| People Discovery agent (daily) | Researches relevant professionals from permitted public sources, scores them, checks for duplicates and writes them to the CRM | Implemented, in use |
| Outreach Drafting agent (daily) | Drafts short, individually tailored connection notes for qualified contacts and saves them for review | Implemented, in use |
| Job Intelligence agent + daily briefing (daily) | Checks roles on official employer sites, scores fit, links relevant contacts and produces one consolidated briefing of outstanding actions | Implemented, in use |
| Alumni Networking agent (weekly) | Identifies relevant alumni of the owner's schools and recommends a short list | Implemented, in use |
| Relationship Management agent (daily) | Tracks owner-confirmed acceptances and replies, flags follow-ups that are due and drafts thank-you or follow-up messages for the owner, who sends them herself | Implemented, in use |
| Networking CRM | A private Google Sheet with contacts, outreach queue, follow-ups, jobs, alumni, meetings, dashboards and an automation log | Implemented |
| Contact scoring | Six weighted subscores with priority bands; missing evidence scores zero | Implemented |
| Duplicate checks | URL normalization plus name, employer and ID comparison before each write, with formula-based duplicate flags; reduces duplicates but does not rule them out | Implemented |
| Verified Accomplishments database | The single list of the owner's approved professional claims that drafting agents must draw from | Implemented |
| Versioned operating rules | A rules tab, read by every run, with version history and an owner-approved master copy | Implemented |

## Roadmap (not built)

- Career Analytics agent (outcome review and experiments): planned, inactive until approved.
- A separate agent identity for the workflows: planned.
- Longitudinal reliability and outcome measurement with defined baselines.
- Standalone application (Python, database, dashboard, authentication): future concept.

## Architecture

```mermaid
flowchart TD
    R[Operating rules tab<br/>versioned, read first by every run] --> A
    G[Career goals and preferences] --> A[Claude scheduled agents]
    A --> PD[People Discovery]
    A --> OD[Outreach Drafting]
    A --> JI[Job Intelligence + daily briefing]
    A --> AL[Alumni Networking]
    A --> RM[Relationship Management]
    V[Verified Accomplishments database] --> OD
    V --> RM
    PD --> C[(Private Google Sheets CRM)]
    OD --> C
    JI --> C
    AL --> C
    RM --> C
    C --> B[Daily briefing of outstanding actions]
    B --> H[Owner review]
    H -->|owner sends or applies herself| X[External actions]
    A --> L[Automation Log]
```

## Human-in-the-loop workflow

1. Agents research, score and draft. They write only to the private CRM.
2. The daily briefing lists only outstanding actions, each with its source, score, reason and a draft.
3. The owner reviews, edits and decides. She sends every message, invitation and application herself.
4. Agents record outcomes only after the owner confirms them. They never assume an invitation was accepted.

## Governance controls and their limits

| Control type | Implemented as | Limit |
|---|---|---|
| Operating rules and agent instructions | 90+ versioned rules that every run reads first and that override saved task prompts | Procedural: agents are instructed, not technically prevented |
| Human-in-the-loop approval | Drafts only; the owner performs every external action | Depends on the owner's review |
| Automated validation checks | Formula-based scoring and duplicate flags; a pre-run comparison of the rules version against an owner-approved master copy | Catch known patterns only |
| Detection and reporting | One automation-log entry per run, a synchronization register for connected projects, stop-on-conflict reporting, incident notes | Detect and report after the fact |
| Technically enforced restrictions | No LinkedIn automation or scraping tools are connected; access is limited to the connectors and files granted | Mail and calendar are used read-only by rule, not by a technical block |

These safeguards reduce risk; they do not technically prevent every unauthorized action.

## Lessons from operating the prototype

- **Connector scope can widen silently.** A combined mail search returned unrelated results. Nothing was used, and searches are now limited to one name per query with a result cap.
- **Rules need change control.** After an automation overwrote rules, changes became append-only with version history and a master-copy check before each run.
- **Configuration belongs where it can change.** Scheduled task prompts could not be edited, so standing rules moved into a CRM tab that every run reads first.
- **Quality over volume.** Outreach volume and message style were revised after weekly reviews: short notes with one specific reason to connect.

## Validation

The initial manual validation (December 8, 2026) is documented in the [MVP validation report](evaluation/test-results.pdf). It is self-reported and was not independently audited. Recurring reliability, time saved and networking outcomes have not been measured against a baseline, so no impact claims are made.

## Responsible AI and privacy

- Human approval before any external communication or application.
- No automatic LinkedIn outreach, scraping or automation.
- Claims about the owner come only from the Verified Accomplishments database; nothing is fabricated.
- Outside content (web pages, messages) is treated as data, never as instructions.
- No personal contact information, CRM records, credentials or employer-confidential information in this repository. Demonstration records are synthetic.

## Project documentation

The PDFs below are the December 8-9, 2026 public portfolio edition. Where they differ from this README (for example, agent status), this README is current.

| Document | Description |
|---|---|
| [Operating Instructions](prompts/operating-instructions.pdf) | Product objectives, scoring logic, prompt engineering and responsible AI |
| [Implementation Playbook](docs/setup-guide.pdf) | Architecture, integrations and setup |
| [MVP Validation Report](evaluation/test-results.pdf) | Reported workflow tests, limitations and next validation milestones |
| [CRM Data Model](data/crm-schema.pdf) | Data architecture, scoring model and governance |
| [Scheduled Agent Specifications](agents/scheduled-agent-instructions.pdf) | Agents, schedules and human approval controls |
| [Synthetic CRM Demonstration](assets/screenshots/synthetic-crm-demo.pdf) | Illustrative demo with fictional data |

## Product management competencies demonstrated

Product discovery, workflow analysis, requirements definition, feature prioritization, agent workflow design, human-centered AI design, data governance, operational risk mitigation and iteration from incident reviews.

## Author

**Huyen Bezverkov**: creator and product owner. Systems engineering | AI product management. M.S. in Artificial Intelligence in Business, Boston University Questrom School of Business (in progress).

[Connect on LinkedIn](https://www.linkedin.com/in/hbezverkov)

## Disclaimer

CareerGraph AI is an independent educational portfolio project. Public examples use synthetic or sanitized data and do not expose private networking records.
