# PropertyOps Intelligence

**From maintenance requests to operational intelligence.**

A Python-first, interactive property operations prototype combining maintenance coordination, explainable analytics, resource management and operational planning. Independent AI-assisted learning portfolio, inspired by common property operations workflows. All data is synthetic; no employer or resident records are used.

[**Launch the free interactive demo**](https://dgutensohn03.github.io/PropertyOps/) · [Engineering case study](https://dgutensohn03.github.io/PropertyOps/case-study/) · [Python study guide](docs/CASE_STUDY.md) · [Automated checks](https://github.com/dgutensohn03/PropertyOps/actions)

## Contents

[Preview](#application-preview) · [Walkthrough](#explore-in-three-minutes) · [Capabilities](#engineering-highlights) · [Architecture](#one-interface-two-runtime-modes) · [Data model](#data-model) · [API](#api-reference) · [Metrics](#metric-definitions) · [Engineering decisions](#engineering-decisions) · [Setup](#run-locally) · [Testing](#verify-the-application) · [Documentation](#technical-documentation) · [Limitations](#scope-and-limitations)

## Project at a glance

| | |
| --- | --- |
| Purpose | Connect maintenance execution and resource planning with explainable operational analytics |
| Project type | Independent, AI-assisted engineering and learning prototype |
| Data | 1,284 reproducible fictional work orders; simulated date December 1, 2026 |
| Frontend | Responsive dependency-free browser interface, local preferences and coordinated filters |
| Backend | Python, FastAPI, Pydantic, Pandas, SQLAlchemy, SQLite/PostgreSQL |
| Delivery | GitHub Pages public demo; local Docker Compose API; optional unprovisioned Azure templates |
| Evidence | [Release workflows](https://github.com/dgutensohn03/PropertyOps/actions) and [actual application screenshots](https://dgutensohn03.github.io/PropertyOps/previews/desktop-overview.png) |

[Back to developer portfolio](https://dgutensohn03.github.io/dg-portfolio/)

## AI & Data Platform — verified integration

The local lakehouse extension adds PySpark, Delta Lake, validated Gold metrics and read-only MCP retrieval. [Integration checks passed](https://github.com/dgutensohn03/PropertyOps/actions/runs/47243076062) for the pipeline and MCP reconciliation. The public demo is deterministic and does not run an LLM.

## Application preview

[![Actual desktop overview captured by Chromium during deployment](https://dgutensohn03.github.io/PropertyOps/previews/desktop-overview.png)](https://dgutensohn03.github.io/PropertyOps/)

[Work-order screenshot](https://dgutensohn03.github.io/PropertyOps/previews/desktop-work-orders.png) · [Planning screenshot](https://dgutensohn03.github.io/PropertyOps/previews/desktop-planning.png) · [Mobile overview](https://dgutensohn03.github.io/PropertyOps/previews/mobile-overview.png) · [Case study screenshot](https://dgutensohn03.github.io/PropertyOps/previews/desktop-case-study.png)

Images are captured from the exported application by Chromium during the Pages build, not mockups. The full visual audit is available in [GitHub Actions](https://github.com/dgutensohn03/PropertyOps/actions/workflows/visual-audit.yml).

## Explore in three minutes

| Explore | What it demonstrates |
| --- | --- |
| [Copilot](https://dgutensohn03.github.io/PropertyOps/copilot/) | Ask about urgent work, maintenance costs or backlog; inspect ranked evidence |
| [Data Platform](https://dgutensohn03.github.io/PropertyOps/data-platform/) | Explore dataset grain, lineage and pipeline design |
| [Overview](https://dgutensohn03.github.io/PropertyOps/#overview) | KPIs, portfolio health, service trends and actionable drill-downs |
| [Work orders](https://dgutensohn03.github.io/PropertyOps/#work-orders) | Create, assign and update requests; coordinate fictional resident access |
| [Recommendations](https://dgutensohn03.github.io/PropertyOps/#intelligence) | Explainable, rule-based findings using selected records |
| [Forecast & scenarios](https://dgutensohn03.github.io/PropertyOps/#planning) | Trailing historical average, forecast error and capacity/cost scenarios |
| [Make-ready](https://dgutensohn03.github.io/PropertyOps/#turns) | Unit turnovers, technician assignments and readiness checklists |
| [Inventory](https://dgutensohn03.github.io/PropertyOps/#inventory) | Stock movements, reorder thresholds and operational records |
| [Reports](https://dgutensohn03.github.io/PropertyOps/#reports) | Executive summary, print and CSV export |

The free demo requires no login. Edits persist in your browser, not a shared database. Use the reset option to restore fictional records. Simulated role selection is not a security feature.

## Engineering highlights

- **Lakehouse and AI serving:** PySpark/Delta medallion pipeline, validated Gold snapshot, source hash, reconciliation and actual MCP stdio communication. Optional Ollama interpretation is separate and not yet runtime verified.

- **Python data engineering:** deterministic generation of 1,284 fictional work orders, CSV/JSON ETL, Pydantic validation, UTC normalization and atomic imports.
- **Business intelligence:** Pandas metrics, operational health score, rule-based recommendations, workload forecasts and property benchmarking.
- **Application engineering:** FastAPI, validated REST mutations, SQLAlchemy, SQLite/PostgreSQL, revision-checked module snapshots and transactional audit events.
- **Product experience:** responsive HTML/CSS/JavaScript, coordinated filters, work-order board, resident directory, make-ready, preventive maintenance, assets, vendors, budgets, global search and guided learning.
- **Delivery and reliability:** Alembic migrations, Docker Compose, Playwright, GitHub Actions, request tracing, health probes, dependency auditing and optional Azure Bicep templates.
- **Security foundation:** optional Entra delegated bearer-token verification and manager/supervisor/analyst API roles; not interactive browser authentication or tenant isolation.

## One interface, two runtime modes

```mermaid
flowchart TD
    A[Deterministic Python seed] --> B[Pydantic and ETL]
    B --> C[Pandas metrics and dashboard contract]
    C --> D[Static snapshot]
    D --> E[GitHub Pages interface]
    E --> F[Browser storage]
    B --> G[(SQLite or PostgreSQL)]
    G --> H[FastAPI and validated writes]
    H --> I[Same interface in local API mode]
    I --> H
    H --> G
    H --> J[Revision-linked audit and telemetry]
```

| Environment | Availability | Storage / identity |
| --- | --- | --- |
| GitHub Pages | Public portfolio demo | Browser-local, simulated roles |
| Local FastAPI / Docker | Runnable prototype | SQL persistence; local demo auth mode |
| Optional Entra API mode | Implemented, mock-verifier tested | Single-portfolio role enforcement; API clients only |
| Azure pilot | Templates compile; not provisioned | Proposed internal Container Apps, private PostgreSQL and Log Analytics |

## Data model

The diagram describes actual persisted tables. Dashed relationships are enforced by application conventions rather than database foreign keys. Resident directory and property identifiers are derived from the fictional dataset; there are no separate resident/property tables.

```mermaid
erDiagram
    WORK_ORDERS ||..o| WORK_ORDER_DETAILS : "order_id convention"
    WORK_ORDERS ||..o{ MAINTENANCE_HISTORY : "order_id convention"
    MODULE_SNAPSHOTS ||--o{ MODULE_AUDIT : "module FK"
    WORK_ORDERS {
        string id PK
        string property_id
        string category
        string priority
        string status
        text created_at
        text closed_at
        float cost
    }
    WORK_ORDER_DETAILS {
        string order_id PK
        text payload
    }
    MAINTENANCE_HISTORY {
        string id PK
        string order_id
        string timestamp
        string action
        text payload
    }
    TECHNICIAN_PROFILES {
        string name PK
        text payload
    }
    MODULE_SNAPSHOTS {
        string name PK
        integer revision
        json payload
    }
    MODULE_AUDIT {
        string id PK
        string module FK
        integer revision
        string timestamp
        json changes
        string actor
    }
```

Module snapshots cover maintenance, resources and planning. Pydantic validates nested records, duplicate IDs, property/technician references, vendor relationships and quantity bounds. A revision check rejects stale saves. Module audit events are committed in the same transaction as changes. Work-order history uses a separate event table. See [database operations](docs/DATABASE_OPERATIONS.md) and [data model notes](docs/DATA_MODEL.md).

## API reference

| Method | Endpoint | Responsibility |
| --- | --- | --- |
| GET | /api/copilot/{topic}?source=gold | Bounded evidence from published Gold via MCP; operational source also supported |
| GET | /api/data-platform | Published snapshot metadata and validation status |
| GET | /api/dashboard | Enriched dashboard contract |
| GET | /api/properties | Property identifiers |
| GET | /api/summary | Property-filtered reference metrics |
| GET | /api/work-orders | Paginated work orders |
| POST | /api/work-orders | Create validated order |
| PUT / DELETE | /api/work-orders/{rid} | Update or remove an order |
| GET / POST | /api/technicians | List or create profiles |
| PUT / DELETE | /api/technicians/{name} | Edit or remove eligible profile |
| GET / PUT | /api/modules/{name} | Read or revision-check module save |
| GET | /api/modules/{name}/audit | Revision-linked audit events |
| GET | /livez, /api/health | Process and database health |
| GET | /api/metrics | Process-local request statistics |

Example (local fictional demo only):

```sh
curl 'http://127.0.0.1:8000/api/work-orders?property_id=P-01&limit=5&offset=0'
curl 'http://127.0.0.1:8000/api/modules/planning'
```

Use the generated OpenAPI interface at http://127.0.0.1:8000/docs for request schemas. In Entra mode, protected data endpoints require delegated bearer tokens. HTTP 409 means a conflicting/stale write or protected relationship, 422 means validation failed, and 413 means a request exceeds the body limit.

## Metric definitions

| Metric | Definition |
| --- | --- |
| Resolution rate | Closed orders / all orders × 100 |
| Average resolution | Mean elapsed hours of closed orders only |
| Recorded cost | Sum of work-order costs, not paid invoices |
| Urgent open | Open orders with urgent priority |
| Health score | Weighted resolution (40%), assignment (25%), access (20%), capacity (15%); missing components excluded and weights renormalized |
| Forecast | Mean of the last three complete interior months; rolling-origin mean absolute error when possible |
| Budget comparison | Work-order costs attributed to creation month, compared against fictional allocations |

Metrics describe synthetic records. They are not actual business outcomes or industry benchmarks. Recommendations use deterministic business rules, not a trained AI model.

## Engineering decisions

| Decision | Rationale | Tradeoff |
| --- | --- | --- |
| One UI, two delivery modes | Free interactive demo plus a runnable persistent backend | Browser storage is not shared SQL data |
| Python-first analytics | Explicit, testable business definitions | Small datasets recomputed in the browser for responsiveness |
| Snapshot revisions | Detect stale module edits without silent overwrites | Not normalized concurrent relational domain storage |
| Deterministic synthetic data | Reproducible tests and safe public demo | Not representative production statistics |
| Internal cloud template | Make a private pilot architecture inspectable | No live Azure resources or integration verification |

## Repository map

| Path | Purpose |
| --- | --- |
| app/seed.py, models.py, etl.py | Generate, validate and import |
| app/analytics.py, intelligence.py, planning.py | Metrics and explainable decisions |
| app/db.py, operations.py, module_store.py | SQL, domain edits and audits |
| app/main.py, security.py, hardening.py | API and protection |
| app/static/ | Shared browser experience |
| migrations/ | Alembic upgrades |
| infra/ | Optional Bicep templates |
| tests/ | Unit, API and browser regression tests |
| scripts/screenshot_audit.py | Real Chromium screenshots and layout checks |
| .github/workflows/ | Quality gates and Pages publication |

## Run locally

Python 3.11 or 3.12:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
alembic upgrade head
python -m app.bootstrap
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Windows PowerShell activation: `.venv\Scripts\Activate.ps1`.

Or use Docker and PostgreSQL:

```bash
docker compose up -d --build
docker compose exec api python -m app.bootstrap
```

Open http://127.0.0.1:8000 and http://127.0.0.1:8000/docs. Bootstrap populates an empty database without replacing existing work orders. The separate ETL importer replaces a snapshot; never run it against real operational records. Container startup applies migrations rather than re-seeding.

## Verify the application

```bash
python -m pytest -q
python -m pip install pytest-playwright
python -m playwright install chromium
python -m pytest tests/browser -q
```

[GitHub Actions](https://github.com/dgutensohn03/PropertyOps/actions) is the source of current test and deployment status. CI includes Python tests, browser regression, Bicep compilation, dependency auditing and an isolated PostgreSQL container restart smoke test. Pages publication is gated by tests. These checks do not establish formal accessibility conformance or production security.

## Technical documentation

| Resource | Contents |
| --- | --- |
| [Engineering case study](https://dgutensohn03.github.io/PropertyOps/case-study/) | Business problem, design decisions and interactive walkthrough |
| [Python study guide](docs/CASE_STUDY.md) | Implementation concepts, exercises and interview prompts |
| [API and architecture notes](docs/PORTFOLIO_GUIDE.md) | Module boundaries, key endpoints and engineering tradeoffs |
| [Database operations](docs/DATABASE_OPERATIONS.md) | Migration and backup guidance |
| [Security](docs/SECURITY.md) | Optional Entra API setup and outstanding security gates |
| [Operations runbook](docs/OPERATIONS_RUNBOOK.md) | Health, request telemetry and incident troubleshooting |
| [Azure pilot](docs/AZURE_PILOT.md) | Infrastructure planning, costs and limitations |
| [Deployment checklist](docs/CLOUD_DEPLOYMENT_CHECKLIST.md) | Optional internal cloud pilot review |
| [Release history](docs/RELEASE_HISTORY.md) | Incremental project development |

## Scope and limitations

This is a fictional single-portfolio prototype, not production property-management software. Module persistence uses validated JSON snapshots rather than fully normalized domain tables. Remaining gates include interactive Entra login, property/tenant isolation, technician-specific access, live cloud identity and networking checks, registry and Key Vault integration, centralized alerts, load tests and recovery drills. No real Azure deployment, business savings or real-world outcome is claimed. Forecasts are descriptive baselines, and recommendations are explainable rules rather than predictive AI.

Keep unauthenticated API mode local. Never enter real resident or employer information. Paid cloud services are optional and have not been provisioned.

## Explore PropertyOps Copilot

Open Copilot from the Intelligence navigation. Select urgent work orders, recorded costs, or backlog to see the five highest-ranked properties and portfolio totals. The static demo computes evidence at export time from fictional records; it does not use an LLM or reflect browser edits. The local FastAPI version reads the current work-order snapshot. To optionally enable local model interpretation, run Ollama on the same host, pull a model and set PROPERTYOPS_OLLAMA_MODEL to its installed name before starting the API. Model output is advisory; compare it with the evidence. No API key is required. This is a bounded question interface, not an unrestricted chatbot. The local Copilot now supports a Gold source through a real stdio MCP client. See [data platform setup](data_platform/README.md) to publish a snapshot, then select Published Gold via MCP in Copilot. The public Pages demo still uses the fixed operational export. Gold retrieval and optional LLM interpretation are separate: the model summarizes bounded tool evidence rather than choosing arbitrary tools.

### Guided demo: from question to evidence

1. Open **Copilot** in Intelligence. Type “Which properties need urgent attention?” or select a preset. The bounded rule-based router supports three portfolio-wide metrics; it declines unsupported scope. It is not an unrestricted chatbot.
2. Review the ranked properties, portfolio total and source label. Optional local LLM interpretation is advisory.
3. Open **Data Platform** to see the dataset status, pipeline explanation and catalog. Pages displays export record counts; it does not run Spark. The local status view reports validated Gold publication metadata when available, not live job history.
4. For the full local demonstration follow [lakehouse setup](data_platform/README.md), select Gold via MCP and compare the returned metrics with the operational snapshot.

### Verify optional local model inference

With the local application stopped, install Ollama, start its service and pull a supported local model (for example `llama3.2:3b`). Set `PROPERTYOPS_OLLAMA_MODEL=llama3.2:3b` before starting FastAPI. Publish a synthetic Gold snapshot using the [lakehouse setup](data_platform/README.md). Run `curl 'http://127.0.0.1:8000/api/copilot/urgent?source=gold'` and verify `mode` is `local-llm`, the answer is nonempty, and the report matches the displayed evidence. If the mode is `analytics`, inference has not succeeded. Model interpretation is advisory, not independently certified. Actual inference is not yet verified by the published CI runs.
