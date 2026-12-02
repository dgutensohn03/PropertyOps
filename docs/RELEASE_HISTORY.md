# Development history

Historical release notes; earlier descriptions reflect their release dates and may be superseded. Refer to the current README for present capabilities.

## Cloud integration · 5.0h (increment)

The optional infrastructure now includes a VNet, delegated application/database subnets and linked private DNS, plus an internal Container Apps environment configuration. A separate CI workflow builds the Docker image and exercises local PostgreSQL migration, seeding, API writes and restart persistence. See [deployment checklist](CLOUD_DEPLOYMENT_CHECKLIST.md). No image publishing or Azure provisioning occurs. Registry/Key Vault, live identity, network validation and remaining security gates require further work.

## Security hardening · 5.0g (increment)

API writes are capped at 4 MiB, response security headers are applied, module writes validate property and technician references, SQLite foreign keys are enabled and database connections are checked before reuse. A separate scheduled dependency audit uses pip-audit. Existing snapshot validation remains application-level and is not a complete concurrent referential-integrity guarantee. Interactive Entra login, property isolation, normalized domain tables and live cloud security testing remain outstanding. The public demo is unaffected.

## Operational reliability · 5.0f

Server-generated request IDs, structured HTTP events, process-local request counters and mean latency, separate liveness/readiness endpoints and manager-restricted metrics in Entra mode. See [operations runbook](OPERATIONS_RUNBOOK.md). Centralized monitoring and load tests remain future work.

## Cloud infrastructure · 5.0e (first increment)

Optional Bicep building blocks under `infra/` describe an internal Container Apps API, Log Analytics and a separately provisioned private PostgreSQL server. The infrastructure workflow compiles templates only and never creates resources. Network integration, registry authentication, Key Vault, live identity verification and the full deployment review remain outstanding. See [Azure pilot guidance](AZURE_PILOT.md). The public Pages demo is unchanged.

## Security foundation · 5.0d (first increment)

Optional Entra delegated bearer-token verification protects data APIs in `PROPERTYOPS_AUTH_MODE=entra`. Manager, supervisor and analyst roles are enforced server-side; module audit events record the verified principal. The default demo mode is unauthenticated and must remain localhost-only. Entra mode currently supports API clients, not interactive browser login. All permitted readers can see the single fictional portfolio; there is no property or tenant isolation, technician self-service authorization or authenticated work-order audit identity yet. See `docs/SECURITY.md` before attempting any hosted deployment.

## Database integrity · 5.0c (first increment)

Alembic establishes the existing prototype schema and adds revision-linked module audit events in the same transaction as module saves. Run `alembic upgrade head` before starting a persistent API; Compose does this automatically. `/api/modules/{name}/audit` exposes recent module changes. Audits identify changed record IDs and scalar preferences, not authenticated actors; initial saves are recorded relative to an empty stored snapshot. Existing module snapshots are retained; normalized domain tables and tenant-level constraints remain future work. Back up a persistent database before migration. Downgrades are intentionally disabled rather than silently deleting records. Local test initialization still uses SQLAlchemy metadata.

## Shared data integration · 5.0b

Maintenance, resource and planning screens now use asynchronous confirmed writes: browser storage on Pages, revision-checked SQL module endpoints in API mode. Stale revisions produce a reload warning; failed writes do not replace local in-memory records. API mode does not import existing browser-local module data. This remains a localhost-only fictional prototype, with authentication, tenant isolation and normalized relational migrations still pending.

## Hosted prototype foundation · 5.0a

New SQL-backed module snapshot endpoints at `/api/modules/{maintenance|resources|planning}` validate records and enforce optimistic revisions (409 on stale writes). This is a prototype API foundation, not authenticated or tenant-isolated. The newer UI modules still use browser-local storage pending the asynchronous adapter integration. Docker Compose no longer replaces work orders on startup. To populate a fresh local database, run `docker compose up -d --build` followed by `docker compose exec api python -m app.bootstrap` (once, then refresh the UI). This command refuses to replace existing work orders; the older ETL command remains an explicit destructive snapshot import. Keep the API bound to localhost and use fictional data only.

## Quality assurance · 4.6

Browser regression tests exercise all main views, local work-order creation and reload, role selection, global search, learning checks, turnover checklists, stock movements, mobile navigation and report export. Install `pytest-playwright`, run `python -m playwright install chromium`, then `python -m pytest tests/browser -q`. Pages deployment now requires the browser suite to pass. Reset restores all fictional local operational datasets and learning progress while retaining appearance preferences. Technician deletion checks locally assigned maintenance records as well as work orders. These checks do not establish complete accessibility or production readiness.

## Executive experience · 4.5

Executive reports use independent property and creation-month filters, printable branding and CSV work-order summary metrics. Current resource and maintenance snapshots are explicitly distinguished from historical cohorts. Global search indexes fictional work orders, residents, technicians, resource records, maintenance and planning actions, and pages; some results navigate to the matching module rather than individual records. The learning center includes six source-linked lessons and locally tracked knowledge checks. Navigation groups are collapsible. No new external services are required.

## Resources and finance · 4.4

Inventory, equipment, fictional vendors and monthly property allocations support local CRUD, stock receipt/usage history, warranty and condition tracking, and budget comparisons recalculated from work-order costs. Overview alerts surface low stock, poor equipment condition and overspending. Costs are attributed by work-order creation month, not invoice or payment date. New resource records are browser-local in both modes; no accounting, procurement or real vendor integrations exist. Equipment service notes are manual, not automatically linked repair history.

## Maintenance operations · 4.3

Make-ready and preventive maintenance modules include fictional unit turns, editable checklists, technician assignments, move-in deadlines, recurring service schedules, completion and calculated next due dates. Python generates initial records and reference summaries; browser changes persist locally in a separate namespace in both demo and API modes. The overview displays portfolio-wide overdue alerts. SQL persistence and authenticated workflows for these new modules remain future work. The simulated day is December 1, 2026.

## Advanced analytics · 4.2

Forecast & scenarios includes a three-month trailing mean with rolling-origin mean absolute error, a capacity and cost calculator, local configurable targets, property comparisons and printable reports. Improvement plans support manually entered fictional actions, owners, due dates and progress stored locally. Forecasts are descriptive baselines, not validated seasonal predictions; targets do not change the recommendation engine. Benchmark rates are not adjusted for case mix or property size. No real notifications or tasks are dispatched.

## Intelligent workspaces · 4.1

Four simulated role perspectives, active technician assignments, date-scoped daily briefing and explainable weighted health scoring. Scores exclude missing denominators and expose included weight. Demo roles are navigation preferences, not authorization. Existing browser data remains intact.

## Operational intelligence · 4.0 foundation

Actionable maintenance recommendations use actual selected records, with Python reference metrics and browser recalculation after edits. See [deployment readiness](DEPLOYMENT_READINESS.md) for the path from the public demo to a secured hosted prototype. Targets are illustrative demo policy, not industry benchmarks.

## Interface refinement · v3.2

The interface uses a custom architectural line-art wordmark, consistent SVG close controls, clearer destructive actions, anchored dialog action rows, improved responsive spacing and content-hashed CSS/JavaScript links in the Pages export. The v3.1 local data namespace is retained so existing browser edits are preserved.

## Active demo dataset · v3.1

The reproducible demo is anchored to December 1, 2026. It models seasonal category demand, uneven property workloads, a recent open backlog, skewed repair times, varied costs, fictional residents, assigned/in-progress/on-hold requests, access coordination and upcoming appointments. It is a simulation, not live operational data. The v3.1 browser storage namespace starts a fresh demo without overwriting the earlier saved namespace.

Technician profiles can be created, edited and deleted through the team directory and Python API. Profiles with work-order references cannot be deleted; availability can be changed instead. Names are immutable assignment keys in this demo. Production systems should use stable technician IDs, soft deletion, authentication and relational constraints.

## Maintenance workspace

- Fictional resident directory and units, technician assignments, permission to enter (PTE), appointment requirements and access notes.
- Create, edit and delete work orders; save workflow status, costs, repair notes and scheduling details.
- Maintenance board, technician workload, appointment list, activity history, executive summary and guided tour.
- Pages changes persist in local storage only; the local FastAPI application persists changes and history in SQL transactions. Use fictional information only. Do not expose the unauthenticated API to public networks.
- The separate case study explains design and engineering. Forecasting is limited to a descriptive historical mean; production cloud hosting, import UI and advanced scheduling are not implemented.

## Product experience

- Responsive workspace navigation: overview, work orders, property comparison and implementation case study.
- Five coordinated filters: property, creation month, category, priority and status.
- KPI drill-downs, volume / resolution / cost trends, service mix and property watchlist.
- Searchable, sortable and paginated work-order table; individual record detail dialogs.
- CSV export of the complete filtered selection (including search when applicable).
- Light and dark themes, keyboard focus indicators, accessible chart data tables and reduced-motion support.
- Python-generated snapshot and live API share a versioned dashboard data contract; browser filtering avoids a server round-trip for this small demonstration dataset.

