# PropertyOps deployment readiness

## Current modes
GitHub Pages: synthetic Python-generated snapshot, browser-local persistence and client-side recalculation. FastAPI: same UI with SQL-backed work-order and technician operations. Neither is approved for real resident data.

## Local development
Install requirements-dev.txt, run python -m app.seed, python -m app.etl data/demo.json, then python -m uvicorn app.main:app --reload. Run python -m pytest -q. Docker Compose is a disposable demonstration environment; its seed/import may replace data.

## Production-oriented path
Use Azure Container Apps or App Service, managed PostgreSQL, Entra ID authentication, managed identities, Key Vault, private database connectivity, Blob Storage for attachments, and Azure Monitor. Infrastructure is not yet provisioned or validated. Create schema migrations and remove destructive seed behavior before any pilot. Enforce organization/property scoping and role permissions server-side; validate all changes, use stable IDs and transactional audit events. Encrypt data in transit and at rest, test backups and restores, define retention, establish incident response, and perform security and accessibility reviews. Do not publish secrets or real resident records to GitHub.

## Intelligence
app/intelligence.py computes reference metrics from enriched work orders. The static interface recalculates equivalent metrics after local edits and applies explicit illustrative policy thresholds. No machine learning or industry benchmark is claimed. The recommendation links select the actual matching records. Reset filters clears the recommendation selection.

## Remaining milestones
Browser end-to-end verification, durable multi-user data adapter, authenticated role enforcement, migrations, forecasting validation, inventory/make-ready workflows, infrastructure-as-code, monitoring and security testing.
