# PropertyOps Intelligence

> **Version note:** This is the original Python fundamentals learning guide. Some historical implementation descriptions predate later operational, security, migration, and browser features. For current functionality and installation, see the [README](../README.md) and [engineering walkthrough](PORTFOLIO_GUIDE.md).

## Implementation case study & Python technical interview study guide

**Project type:** Independent, synthetic-data portfolio demonstration  
**Focus:** Python application engineering, data quality, ETL, SQL, analytics, REST, testing and deployment design.  
**Status:** Working local reference implementation; 11 automated tests passed with SQLite. PostgreSQL and cloud deployment are designed, not verified deployments.

## 1. Business problem and requirements

Property operations teams need to see which maintenance categories generate the most work, how many orders are still open, how quickly completed orders are resolved and how costs vary. Operational records may arrive as CSV exports or JSON from another system. Inconsistent timestamps, duplicate IDs and invalid status transitions can cause misleading dashboards. The project simulates that workflow without using employer or resident information.

Functional requirements: import an entire CSV/JSON snapshot; reject malformed input before altering existing data; store normalized records; calculate consistent KPIs; filter by property; show category counts and monthly mean resolution hours; expose records through a bounded API; report database connectivity.

Nonfunctional requirements: deterministic sample data, reproducible tests, portable local setup, explicit data definitions, clear separation of responsibilities and no proprietary data. Security, actual cloud availability and enterprise scalability are future requirements, not claims of the current implementation.

**Point of interest:** The project connects operational understanding with data engineering. A dashboard is only as trustworthy as the upstream definitions and validations.

## 2. Architecture and end-to-end execution

```text
CSV / JSON -> extract -> validate -> normalize -> transaction -> SQL
                                                               |
Browser <- JSON response <- FastAPI <- Pandas aggregation <- SELECT
```

The import is deliberately separate from HTTP serving. The CLI can be triggered manually or by a future scheduler. FastAPI reads the database and serves a same-origin dashboard. The API is read-only; the import command is the only application write path. The analytical module is independent of SQL and HTTP so it is easy to test.

Trace one record: `python -m app.seed` writes fictional JSON. `python -m app.etl data/demo.json` parses it, constructs a Pydantic model, checks timestamps and duplicates, serializes normalized fields and writes a transaction. The server's `/api/summary` handler queries the stored rows, calls `summarize()` and serializes its dictionary. JavaScript fetches JSON and updates the page. Selecting a property repeats the query with `property_id`.

**Interview prompt:** Why not calculate metrics in the UI? Centralizing the business rules in Python makes them reusable across dashboards, reports and integrations, and permits backend tests against known expected values.

## 3. Python foundations: `app/seed.py`

Read `generate(count: int = 1284, seed: int = 42) -> list[dict]`. The annotations document expected inputs and output. Python does not enforce these ordinary type hints at runtime; static tools can analyze them. Default arguments make repeatable generation convenient. `random.Random(seed)` creates an isolated pseudorandom generator, so a fixed seed produces reproducible sample values. This is not suitable for cryptographic randomness.

The function initializes a UTC-aware datetime, builds a list, iterates with `range(count)`, calculates a random creation timestamp and conditionally sets a closure timestamp. `timedelta` expresses duration; f-strings format IDs with leading zeros. Dictionaries represent record fields and `json.dumps` serializes the list. `Path` abstracts filesystem paths. The `if __name__ == '__main__'` guard makes command-line behavior run only when invoked as a module, not when imported in tests.

**Study exercise:** Add a configurable `--count` CLI argument, reject negative values, and test the expected output length. Add a new priority only after coordinating changes to the validation model and tests.

## 4. Data contract: `app/models.py`

`WorkOrder` subclasses `BaseModel`. This is the main example of class-based programming in the application: Pydantic supplies parsing and validation through inheritance. `Literal` restricts values to enumerated strings. `Field` sets length, nonnegative cost and finite-number constraints. `datetime | None` represents either a timestamp or missing closure. Models parse CSV string values into typed values.

The `@model_validator(mode='after')` decorator registers a method that runs after field parsing. Cross-field rules enforce timezone-aware timestamps, consistency between status and closure, and nonnegative resolution duration. The method returns `self`, the validated instance. `raise ValueError` signals a domain violation. `model_validate` creates a model from a mapping and `model_dump` converts it back to a Python dictionary.

Example valid record:

```json
{"id":"WO-00001","property_id":"P-01","category":"HVAC",
 "priority":"normal","status":"closed","created_at":"2026-01-01T08:00:00-07:00",
 "closed_at":"2026-01-02T08:00:00-07:00","cost":120.50}
```

This becomes 15:00 UTC on each day and takes 24 elapsed hours. A naive datetime lacks a timezone and is rejected. A closed order without `closed_at` is rejected. Open orders with `closed_at` are also rejected. This does not model every real workflow (reopened, canceled, assigned, awaiting parts). Those would require additional states and potentially a status history table.

**Point of interest:** Type hints are documentation/static analysis; Pydantic validation is actual runtime enforcement. Current Pydantic defaults can coerce compatible values, and unknown fields are ignored. Strict mode or `extra='forbid'` could tighten the contract.

## 5. ETL: `app/etl.py`

### Extract

`extract(path)` opens files with a context manager (`with`), which closes the resource even if an exception occurs. `csv.DictReader` maps header names to values. `json.load` parses JSON into Python data structures; the code requires a top-level list. File extensions determine which parser is used. Missing files and malformed JSON fail visibly rather than silently loading partial data.

### Transform

`transform(records)` iterates with `enumerate(..., start=1)` so errors point to a human-readable record number. `{**raw, 'closed_at': raw.get('closed_at') or None}` copies a dictionary and normalizes empty CSV closures. A set tracks IDs with efficient average-case membership tests. Duplicate IDs are rejected instead of producing inflated totals or arbitrary last-write-wins behavior. `.astimezone(timezone.utc).isoformat()` converts times to a standard serialized format.

The `try/except` captures malformed record errors and raises a new `ValueError` with context using `raise ... from exc`, preserving the original exception chain. A zero-row import is rejected to protect the existing snapshot. All rows are validated before any replacement begins. This is a fail-fast, all-or-nothing policy; a production pipeline might instead quarantine invalid records and publish a data-quality report.

### Load

`ingest(engine, path)` composes extraction, transformation, schema initialization and transactional replacement. `logger.info` records successful row counts. Separating pure transformation from I/O lets tests validate business rules without needing a real database. The command uses `argparse` for the file path and standard logging instead of sprinkling debug prints throughout core logic.

**Interview prompt:** Is this ETL or ELT? ETL: extraction and transformation occur in Python before the final load. ELT would land raw data first and transform it in the destination.

**Point of interest:** The `seen` set and output list require O(n) memory; the implementation reads the entire file. For millions of records use chunked ingestion, staging tables, unique constraints and bulk COPY or distributed processing, preserving atomic publication.

## 6. SQL and transactions: `app/db.py`

SQLAlchemy Core defines the table through metadata and columns rather than writing a full object-relational model. `id` is the primary key, providing uniqueness at the database layer. `property_id` is indexed because it is the common filter. `metadata.create_all(engine)` creates missing tables; it does not manage schema migrations. Alembic would be appropriate for versioned production schema changes.

`make_engine` accepts an optional URL or reads `DATABASE_URL`, falling back to a local SQLite file. An engine manages dialect and connection pooling. SQLite simplifies development; PostgreSQL is a client/server database better suited to concurrent application workloads. SQLAlchemy abstracts much of the SQL dialect difference, but integration tests against PostgreSQL are still necessary.

```python
with engine.begin() as connection:
    connection.execute(delete(orders))
    if rows:
        connection.execute(insert(orders), rows)
```

This opens a transaction. Successful completion commits, while an exception rolls back. Delete and insert form one logical snapshot replacement, so a failed insert should not leave a successful deletion committed. Repeating the same valid snapshot produces the same logical dataset: idempotency. It does not mean no work is performed. This is a destructive snapshot importer, not incremental synchronization; never use it against a real production work-order table.

`read_orders` builds a SQLAlchemy `select` ordered by ID, adds a conditional `where`, then converts result mappings to dictionaries. SQLAlchemy binds filter values as parameters rather than concatenating user input into SQL. This reduces SQL injection risk for this query path. Authorization is a separate issue; filtering by property does not enforce tenant access.

**SQL study examples:** `SELECT category, COUNT(*) FROM work_orders GROUP BY category;` counts categories. `SELECT COUNT(*) FROM work_orders WHERE status='closed';` counts closures. A production PostgreSQL query could calculate elapsed intervals in SQL using native timezone-aware timestamp columns. Current timestamps are normalized ISO strings for portability; costs use floating point for demo purposes. For production currency use `NUMERIC` and Python `Decimal`.

**Exercise:** Move pagination into the SQL query with `limit()` and `offset()`; add a separate count query. Explain why fetching all rows first is inefficient.

## 7. Analytics: `app/analytics.py`

Pandas builds a tabular DataFrame from records. `pd.to_datetime(..., utc=True)` converts timestamp columns to datetime values; missing closures become `NaT`. Subtracting timestamps creates timedeltas. `.dt.total_seconds() / 3600` expresses elapsed hours and avoids the mistake of using only the remainder seconds of a multi-day duration.

Boolean indexing (`frame.loc[frame['status'] == 'closed']`) selects completed orders. `groupby('category').size()` counts all orders in each category. `closed.groupby('month')['hours'].mean()` calculates mean elapsed hours for closed orders grouped by their creation month. The result is not the mean for closures occurring during that month. List comprehensions turn grouped results into JSON-friendly lists. Explicit `int` and `float` conversions avoid unsupported NumPy scalar serialization. Rounding is applied to presentation metrics, not individual durations before aggregation.

| KPI | Calculation | Edge case |
| --- | --- | --- |
| Total | Number of rows | 0 for empty selection |
| Closed/open | Closed count; total minus closed | 0 for empty |
| Resolution rate | Closed / total × 100 | null for empty denominator |
| Average hours | Mean closed order elapsed hours | null if no closures |
| Recorded cost | Sum of cost values | 0 for empty |
| Category counts | Group all records by category | Empty array for empty selection |
| Monthly mean | Closed duration grouped by UTC creation month | Omit months without closures |

Worked example: three orders, two closed after 12 and 36 hours, one still open. Resolution rate = 2/3 × 100 = 66.67%; average duration = (12+36)/2 = 24 hours. Open orders are not zero-hour resolutions. A closure rate alone may be misleading when comparing cohorts with different ages. Real metrics might include SLA compliance, percentiles, overdue backlog and time-window definitions.

**Point of interest:** Vectorized Pandas operations are clear and convenient on modest data; they are not automatically faster than SQL aggregation for large datasets. Push aggregation to SQL or a warehouse when data transfer and memory dominate.

## 8. REST API: `app/main.py`

`create_app(engine=None)` is an application factory. Tests inject an isolated database engine rather than modifying a global production database. The async lifespan context manager initializes the schema before serving requests. `@api.get(...)` decorators register functions as HTTP routes. Synchronous handlers are intentional because SQLAlchemy Core and Pandas operations here are blocking; FastAPI can run sync handlers in a thread pool. Merely changing them to `async def` would not make blocking database I/O asynchronous.

`Query` validates filters and bounds `limit` between 1 and 100. A bad limit returns HTTP 422. A nonexistent property returns a successful empty dataset, not 404, because this is a filtered collection. `/api/health` runs `SELECT 1`, returns 503 if a SQLAlchemy connectivity error occurs, and does not expose internal error details. It is a simple readiness check, not comprehensive monitoring. `/docs` exposes generated OpenAPI documentation. Response shapes are returned as dictionaries; explicit Pydantic response models would improve schema precision and guard accidental field exposure.

The database filter runs in SQL but record pagination currently happens in Python. The API loads rows for a filtered selection into memory. It does not expose mutations, authentication, rate limiting or API version negotiation. API path versioning, authorization and consistent structured error responses would be useful next steps.

**Study exercise:** Use `/docs` to call each endpoint, then use curl. Observe 200, 422 and the empty-result behavior. Add a category filter through the API, repository, UI and tests. Describe how you would handle a database outage and distinguish 503 from 500.

## 9. Browser dashboard: `app/static/`

HTML provides semantic regions, a labeled property selector, KPI cards, category and monthly bar charts and a table. CSS uses grid, responsive layouts, focus styling and an overflow wrapper for small screens. JavaScript uses `fetch`, `async/await`, `Promise.all`, DOM creation and `URLSearchParams`. This is a deliberately dependency-free frontend: the portfolio already demonstrates React and TypeScript; this project highlights Python. A React migration is optional.

`refresh()` creates a request identifier and fetches summary and records in parallel. When a user changes filters quickly, the latest request ID prevents earlier responses from replacing newer results. It does not cancel old network requests; AbortController could reduce unnecessary work. Text is rendered through `textContent` rather than injecting raw HTML. The charts show numerical values alongside visual bars, and the live status announces loading/errors. The table displays the first page only; API pagination is available but no pagination UI is implemented.

Same-origin serving avoids needing permissive CORS for the local demo. The backend owns metrics; the frontend owns presentation. The dashboard source has been created but interactive browser rendering and accessibility audits have not been independently run.

**Exercise:** Add next/previous controls with offset state. Disable next when offset + limit >= total. Test rapid filter changes, zero results, error recovery, keyboard navigation and mobile layouts.

## 10. Automated tests and debugging

`pytest` discovers test functions with `test_` prefixes. A fixture creates a temporary SQLite file, seeds 50 records, yields the engine/path and disposes the engine afterward. Parameterization exercises several bad inputs using one test function. `TestClient` calls FastAPI in-process and activates lifespan when used in a context manager. Test data is deterministic; tests assert known expected values rather than merely checking for truthiness.

The 11 passing test cases cover repeatability, repeated import, duplicate rejection without replacing existing data, four invalid-record scenarios, known KPI calculations, empty/open-only selections, CSV import and API behavior (including filtering, pagination and invalid limits). The duplicate test confirms pre-write validation protects the snapshot; it does not specifically simulate a database insertion failure after deletion.

Additional tests to implement: transaction rollback after an actual SQL insertion error, timezone conversion across offsets, nonfinite costs, malformed JSON, missing headers, database outage, concurrent imports, PostgreSQL integration and browser end-to-end interactions.

Debug workflow: reproduce the bug with a minimal input; inspect the record and exception; write a failing test; fix the smallest responsible layer; rerun the suite; document the reason. Use breakpoints or `python -m pdb`, inspect stack traces, and log meaningful operational context without including sensitive data.

## 11. Containers, CI/CD and cloud roadmap

The Dockerfile starts from Python 3.12 slim, installs runtime dependencies, copies the application, runs as a nonroot user and launches Uvicorn. Compose defines a PostgreSQL service, health check, persistent volume and application service with a connection URL. The demo app waits for database readiness, creates synthetic data and imports it at startup. This reset-on-start behavior is intentional for the demo, not production design. Docker and PostgreSQL were not executed in the creation environment.

The GitHub Actions workflow checks out the repository, installs Python and dev dependencies, and runs pytest on pushes and pull requests. The workflow is configured, not evidence of a successful hosted CI run. CI continuously verifies code changes; CD would additionally deliver tested artifacts to a target environment. No automatic cloud deployment is configured. Dependency ranges are supplied; a production build should use a reviewed lockfile, dependency scanning and version-pinned images/actions.

Proposed Azure design (not implemented): build the image in CI and push to Azure Container Registry; deploy API to Azure Container Apps or App Service; use Azure Database for PostgreSQL Flexible Server; configure managed identities and Key Vault; restrict network access and add Azure Monitor/Application Insights for logs, errors, latency and availability. Run imports separately using a scheduled Container Apps job or orchestration service, rather than replacing data whenever API instances start. Use infrastructure as code (Bicep/Terraform), separate environments and deployment approval gates. Azure Databricks/PySpark could be introduced for larger batches and distributed transformations, not simply to add a technology keyword.

**Interview prompt:** How would you investigate a slow endpoint? Start with request latency and error rate; correlate logs and traces; measure SQL duration, row counts and Pandas processing; inspect query plans and connection pool pressure; then optimize the observed bottleneck. Do not assume CPU or database is always the cause.

## 12. Security, reliability and tradeoffs

The demo uses fictional records and a read-only HTTP API. It is not safe to expose real property data as-is. For a production version, enforce OIDC authentication and role/property-level authorization on the backend; use TLS, managed secret storage, least-privilege DB credentials, network controls, input size limits, audit events, dependency scans and data retention policies. Use separate importer and reader roles. Avoid logging resident names or credentials. Add migrations, backups, restore drills, monitored scheduled jobs and alert thresholds. Validate contracts with actual approved integration partners; no Yardi integration is implemented.

Tradeoffs: full snapshots provide simple idempotency but are destructive and require validation of completeness; incremental loads need change tracking, upserts, tombstones and replay policies. Pandas makes metric code readable but can require significant memory. SQLite is convenient locally but not equivalent to PostgreSQL in concurrency. Synchronous API handlers are straightforward but need bounded workloads. Dependency-free UI focuses attention on Python but lacks component tooling. These decisions are appropriate for a demonstration, not necessarily production.

## 13. Technical interview question bank

1. **What is Python doing in this application?** Generating records, parsing source files, validating domain rules, normalizing timestamps, writing SQL transactions, computing metrics and serving HTTP endpoints.
2. **List vs set vs dictionary?** Lists preserve ordered records; sets provide membership checks for duplicate IDs; dictionaries map named fields to values.
3. **What are decorators?** Functions or mechanisms that wrap/register other functions or classes; FastAPI route decorators and Pydantic validators use them to attach behavior.
4. **How do you ensure data quality?** Field constraints, cross-field validation, duplicate rejection, explicit timezone handling, whole-input validation and database keys.
5. **What is a context manager?** An object implementing entry/exit behavior, used to close files and manage database transaction boundaries.
6. **What is idempotency?** Repeating the same snapshot leaves the same logical dataset; no duplicate records accumulate.
7. **What does a transaction guarantee here?** Atomicity of deletion and insertion when using the transactional database connection; failures roll back the write.
8. **Why UTC?** Consistent comparison and elapsed-time arithmetic across timezone offsets. Display local time separately when business rules require it.
9. **Why Pandas?** Convenient vectorized datetime arithmetic and group-by aggregation. SQL or Spark may be better at larger scale.
10. **What is REST?** Resource-oriented HTTP interfaces; the implementation exposes read-only GET endpoints with query parameters and standard status codes.
11. **What is dependency injection?** Providing a dependency externally; `create_app(engine)` lets tests supply a temporary database.
12. **How would you scale?** Measure first; push pagination/aggregation to SQL, index common filters, stage and bulk-load data, then introduce cache or distributed processing when justified.
13. **How would you protect tenant data?** Authenticate users and check authorized property IDs on every relevant backend request; never trust a frontend filter alone.
14. **What did you verify?** The local Python tests with SQLite passed; PostgreSQL, Docker, browser behavior and Azure need separate verification.
15. **How would you migrate to Azure?** Containerize the API, use a managed database, separate import jobs, implement secrets/identity/networking and observability, provision via IaC and validate deployment.
16. **What is the difference between a module and package?** A module is an importable Python file; `app` is a package grouping related modules with `__init__.py`.
17. **What is exception chaining?** Raising a contextual exception `from` the original keeps the causal traceback available for debugging.
18. **How does this relate to learning analytics?** Both use event/record ingestion, normalization, metric definitions, aggregation, API contracts and dashboards. Domain semantics differ, but the architecture transfers.

## 14. Hands-on study plan

**Session 1 — Python fundamentals:** run setup; read seed and models; generate five records in a Python shell; explain list/dict/set, loops, functions, classes and annotations without looking at notes. Change the generator and write a test.

**Session 2 — ETL and SQL:** step through import with a debugger; deliberately insert a duplicate and confirm the database count remains unchanged; query the SQLite file with Python or a SQL client; explain transactions and idempotency.

**Session 3 — Data analytics:** build a three-record fixture by hand; calculate expected KPIs manually; compare with Pandas output; implement median and 90th-percentile resolution duration with null handling and tests.

**Session 4 — API and integration:** start Uvicorn; use Swagger and curl; trace an HTTP request from handler through database and analytics; add a filter and response model; verify validation errors.

**Session 5 — Delivery and scaling:** run Docker Compose if available; rerun tests against PostgreSQL; push to a new GitHub repo; inspect the Actions run; document actual results. Draw a proposed Azure architecture and explain why each service is necessary.

**Capstone:** implement SQL pagination, add an SLA metric with a documented threshold, write a test first, update the dashboard, open a pull request and explain your choices in a short recording or README entry. This is a concrete way to make the project your own and establish that you can maintain the Python code.

## 15. Portfolio narrative and honest attribution

Suggested description after you have reviewed, run and extended the implementation: “PropertyOps Intelligence is a personal Python portfolio project exploring how maintenance data can be validated, transformed and exposed through analytical APIs. The application uses FastAPI, Pydantic, Pandas and SQLAlchemy with a responsive dashboard and automated tests.”

The starting implementation and study guide were generated with AI assistance. Be transparent about your role when asked: identify the components you personally studied, modified, tested and deployed. Do not claim production usage, real operational improvements, employer data integration, cloud deployment or engineering work you have not performed. A strong interview discussion is based on your ability to explain tradeoffs, diagnose a failing test and independently implement a change.

## 16. Reference reading

Official documentation to explore alongside the code (links for study; not a claim that these pages were consulted live):

- Python tutorial: https://docs.python.org/3/tutorial/
- Python typing: https://docs.python.org/3/library/typing.html
- FastAPI tutorial: https://fastapi.tiangolo.com/tutorial/
- Pydantic models: https://docs.pydantic.dev/latest/concepts/models/
- Pandas user guide: https://pandas.pydata.org/docs/user_guide/
- SQLAlchemy Core: https://docs.sqlalchemy.org/en/20/core/
- Pytest: https://docs.pytest.org/
- Docker Compose: https://docs.docker.com/compose/
- GitHub Actions: https://docs.github.com/actions
- Azure Container Apps: https://learn.microsoft.com/azure/container-apps/

## Dashboard experience upgrade

See [Dashboard design and implementation](DASHBOARD_DESIGN.md) for the updated information architecture, shared Python data contract, interactive filtering and reporting, accessibility decisions and tradeoffs. This supersedes the original basic dashboard description; the core ETL and API remain in place.
