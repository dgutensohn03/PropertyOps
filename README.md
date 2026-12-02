# PropertyOps Intelligence

**From maintenance requests to operational intelligence.**

A Python-first, interactive property operations prototype combining maintenance coordination, explainable analytics, resource management and operational planning. Independent AI-assisted learning portfolio, inspired by common property operations workflows. All data is synthetic; no employer or resident records are used.

[**Launch the free interactive demo**](https://dgutensohn03.github.io/PropertyOps/) · [Engineering case study](https://dgutensohn03.github.io/PropertyOps/case-study/) · [Python study guide](docs/CASE_STUDY.md) · [Automated checks](https://github.com/dgutensohn03/PropertyOps/actions)

## Release 5.2 — product refinement

Context-sensitive page actions, compact mobile filter disclosure, KPI-first overview hierarchy, sticky identifying table columns and a standalone engineering case study. Browser tests verify responsive navigation and the separate documentation experience.

## Application preview

[![Actual desktop overview captured by Chromium during deployment](https://dgutensohn03.github.io/PropertyOps/previews/desktop-overview.png)](https://dgutensohn03.github.io/PropertyOps/)

[Work-order screenshot](https://dgutensohn03.github.io/PropertyOps/previews/desktop-work-orders.png) · [Planning screenshot](https://dgutensohn03.github.io/PropertyOps/previews/desktop-planning.png) · [Mobile overview](https://dgutensohn03.github.io/PropertyOps/previews/mobile-overview.png) · [Case study screenshot](https://dgutensohn03.github.io/PropertyOps/previews/desktop-case-study.png)

Images are captured from the exported application by Chromium during the Pages build, not mockups. The full visual audit is available in [GitHub Actions](https://github.com/dgutensohn03/PropertyOps/actions/workflows/visual-audit.yml).

## Explore in three minutes

| Explore | What it demonstrates |
| --- | --- |
| [Overview](https://dgutensohn03.github.io/PropertyOps/#overview) | KPIs, portfolio health, service trends and actionable drill-downs |
| [Work orders](https://dgutensohn03.github.io/PropertyOps/#work-orders) | Create, assign and update requests; coordinate fictional resident access |
| [Recommendations](https://dgutensohn03.github.io/PropertyOps/#intelligence) | Explainable, rule-based findings using selected records |
| [Forecast & scenarios](https://dgutensohn03.github.io/PropertyOps/#planning) | Trailing historical average, forecast error and capacity/cost scenarios |
| [Make-ready](https://dgutensohn03.github.io/PropertyOps/#turns) | Unit turnovers, technician assignments and readiness checklists |
| [Inventory](https://dgutensohn03.github.io/PropertyOps/#inventory) | Stock movements, reorder thresholds and operational records |
| [Reports](https://dgutensohn03.github.io/PropertyOps/#reports) | Executive summary, print and CSV export |

The free demo requires no login. Edits persist in your browser, not a shared database. Use the reset option to restore fictional records. Simulated role selection is not a security feature.

## Engineering highlights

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
