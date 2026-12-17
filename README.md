
# CareerGraph AI

### Agentic AI for Strategic Career Intelligence

![AI](https://img.shields.io/badge/AI-Agentic_AI-25364A?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Functional_MVP-2E8B57?style=for-the-badge)
![Product](https://img.shields.io/badge/Product-B2C_SaaS_Concept-64748B?style=for-the-badge)

> Transforming fragmented job searches into structured,
> intelligent, relationship-driven career development.

## Executive Summary

CareerGraph AI is an independent AI product portfolio
project designed to help professionals discover relevant
career opportunities, identify strategic networking
relationships, and manage their career development
through human-supervised AI workflows.

The current Functional MVP uses Claude AI, Google Sheets
and Google Drive; scheduled agent workflows are configured
but not yet verified over time.

## Problem Statement

Traditional job searches rely heavily on manual research,
fragmented information, repetitive outreach, and
inconsistent relationship management.

Professionals often struggle to identify the right
people, prioritize opportunities, and maintain a
structured networking process.

CareerGraph AI explores how agentic AI can reduce
this operational burden.

## Product Vision

Empower professionals to manage their careers
strategically through intelligent opportunity discovery,
relationship prioritization, and responsible automation.

## Target Users

- Career transition professionals
- Technical professionals pursuing leadership roles
- Graduate students
- Product management candidates
- Active job seekers

## Core Product Capabilities

- Strategic contact discovery
- Contact relevance scoring
- Personalized outreach drafting
- Alumni networking
- Job opportunity intelligence
- Structured networking CRM
- Duplicate detection
- Human approval workflows

## Agent Architecture

| Agent | Function | Status |
|---|---|---|
| People Discovery | Discover relevant professionals | Reported enabled |
| Outreach Drafting | Generate personalized messages | Reported enabled |
| Alumni Networking | Identify relevant alumni | Reported enabled |
| Job Intelligence | Discover relevant opportunities | Reported enabled |
| Relationship Management | Manage follow-ups | Planned |
| Career Analytics | Measure networking performance | Planned |

## Technology Stack

- Claude AI
- Claude scheduled workflows (configured; recurring execution not yet verified)
- Google Sheets
- Google Drive
- Prompt engineering
- Structured data management
- Human-in-the-loop AI

The current MVP is a low-code AI workflow implementation.
A standalone software application is a future extension.

## System Architecture

```mermaid
flowchart TD
    A[Career Goals and Preferences] --> B[AI Orchestration]
    B --> C[People Discovery]
    B --> D[Outreach Drafting]
    B --> E[Alumni Networking]
    B --> F[Job Intelligence]
    C --> G[Networking CRM]
    D --> G
    E --> G
    F --> G
    G --> H[Human Review]
    H --> I[User-Approved Actions]
```

## MVP Validation

Initial implementation reports documented:

- 13 of 13 CRM improvements completed.
- 6 of 6 manual workflow tests passed.
- 3 relevant contacts identified in the initial test.
- 3 personalized outreach drafts generated.
- 2 job opportunities identified.

These are preliminary internal MVP test results,
not independently audited performance benchmarks.

**Maturity: Functional MVP (provisional).** The core manual
workflows met the documented MVP acceptance gates in one
self-reported test run on 8 Dec 2026. The results have not
been independently reproduced, recurring scheduled execution
has not been verified, and CareerGraph AI is not
production-ready.

No outreach messages were sent during the initial
reported validation test.

## Proposed Success Metrics

- Qualified contacts discovered per week
- Contact relevance accuracy
- Outreach approval rate
- Connection acceptance rate
- Networking response rate
- Qualified opportunities identified
- Interviews generated
- Time saved per week

Business impact metrics remain to be validated.

## Responsible AI and Privacy

- Human approval before external communications
- No automatic LinkedIn outreach
- No fabricated professional information
- Source verification for discovered opportunities
- Duplicate prevention
- No personal contact information in public datasets
- No credentials or API keys in the repository

## Product Roadmap

### Phase 1: Functional MVP
- [x] Product discovery and planning
- [x] CRM design
- [x] Contact discovery workflow
- [x] Contact scoring workflow
- [x] Outreach drafting workflow
- [x] Initial manual testing

### Phase 2: Workflow Automation
- [x] Initial scheduled agent configuration reported
- [ ] Recurring execution validation
- [ ] Relationship management agent
- [ ] Career analytics agent
- [ ] Longitudinal performance evaluation

### Phase 3: Standalone Application
- [ ] Python-based implementation
- [ ] Interactive dashboard
- [ ] Database integration
- [ ] Configurable AI agents
- [ ] Authentication
- [ ] Deployment

## Product Management Competencies

This project demonstrates:

- Product discovery
- Customer problem identification
- Product requirements definition
- AI agent workflow design
- MVP development
- Data-driven prioritization
- Systems integration
- Quality assurance
- Responsible AI
- Product roadmap development

## Project Documentation

Explore the product strategy, technical implementation,
AI workflows, and validation evidence behind CareerGraph AI.

| Document | Description |
|---|---|
| [Operating Instructions](prompts/operating-instructions.pdf) | Product objectives, scoring logic, prompt engineering, and responsible AI |
| [Implementation Playbook](docs/setup-guide.pdf) | System architecture, integrations, and implementation guide |
| [MVP Validation Report](evaluation/test-results.pdf) | Reported workflow testing, limitations, and improvement opportunities |
| [CRM Data Model](data/crm-schema.pdf) | Data architecture, scoring model, and governance |
| [Scheduled Agent Specifications](agents/scheduled-agent-instructions.pdf) | AI agents, workflow automation, and human approval controls |
| [Synthetic CRM Demonstration](assets/screenshots/synthetic-crm-demo.pdf) | Illustrative product demonstration using fictional data |

### Privacy and Data Governance

All public documentation has been sanitized for portfolio
publication. Demonstration records are synthetic.

Reported MVP validation results are distinguished from
unverified recurring execution and proposed future capabilities.

No private networking records, credentials, or confidential
employer information are included.

## Author

**Huyen Bezverkov**

Systems Engineering | AI Product Management

MS in AI in Business, Boston University Questrom
School of Business — In Progress

[Connect on LinkedIn](https://www.linkedin.com/in/hbezverkov)

## Disclaimer

CareerGraph AI is an independent educational portfolio
project. Public examples use synthetic or sanitized
data and do not expose private networking records.
