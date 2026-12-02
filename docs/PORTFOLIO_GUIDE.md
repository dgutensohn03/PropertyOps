# Engineering walkthrough

## Business problem
Maintenance coordination combines repair prioritization, resident access, staffing, preventive work and costs. The prototype connects these workflows with operational metrics using fictional data, without claiming actual cost reductions.

## Implementation map
- app/seed.py, models.py, etl.py: deterministic synthetic records, validation and transaction-based import.
- app/analytics.py, intelligence.py, workspace.py, planning.py, reporting.py: reference metrics, rule-based findings, weighted health scoring, historical-average forecasting and executive reporting.
- app/operations.py, maintenance.py, resources.py: work-order lifecycle, technician directory and deterministic operational datasets.
- app/module_store.py: typed module snapshot validation, optimistic revision checks and transactional audit records.
- app/main.py, security.py, hardening.py, observability.py: REST routing, optional Entra verification, permission checks, request limits, response headers and process-local telemetry.
- app/static/: responsive interface and shared module adapter; app/export_pages.py: Python static publication.
- migrations/, infra/, .github/workflows/: schema upgrades, optional Bicep and automated checks.

## API overview

| Endpoint | Purpose |
| --- | --- |
| GET /api/dashboard | Enriched work orders and reference metrics |
| GET /api/summary | Property-filtered metrics |
| GET /api/work-orders | Bounded collection pagination |
| POST/PUT/DELETE /api/work-orders | Work-order lifecycle (ID for update/delete) |
| GET/POST/PUT/DELETE /api/technicians | Profiles (name for update/delete) |
| GET/PUT /api/modules/{name} | Revision-checked maintenance, resources or planning snapshots |
| GET /api/modules/{name}/audit | Recent revision audit history |
| GET /livez, /api/health | Liveness and database connectivity |
| GET /api/metrics | Process-local request metrics; managers only in Entra mode |

## Engineering decisions to discuss
1. Why a static demo? It makes the product accessible without paid hosting; local API mode demonstrates persistence separately.
2. Why optimistic revision checks? Avoid silent lost updates in shared module snapshots; a stale revision produces 409 and prompts reload.
3. Why use Pandas and a typed contract? Make business definitions explicit, reject malformed inputs and reproduce results with test data.
4. Why simple forecasting? The synthetic sample is small; a trailing mean and rolling-origin error are easier to explain than unsupported predictive claims.
5. Why not claim production readiness? Snapshot records lack full relational and tenant constraints, interactive login is missing, and real Azure and identity-provider testing have not occurred.

Resolution is closed/all orders; elapsed duration uses closed requests only; budget comparisons use creation-month costs rather than invoices. The health score is an illustrative weighted policy. All records, outcomes and scenarios are fictional.

## Suggested interview demo
Open overview, drill into a work order, change a fictional assignment, show a rule-based recommendation, change a capacity scenario, and inspect inventory or turnover progress. Then discuss the two deployment modes, tests, revision conflict behavior and what would be needed to move to a secured pilot. The source and tests are evidence of implementation; not proof of a real production deployment.
