# PropertyOps AI & Data Platform

An optional local lakehouse extension, not a deployed Databricks service. Uses only synthetic work-order data and the existing PropertyOps validation contract.

## Run

Use Python 3.11 and Java 17. Install the root requirements and data_platform/requirements.txt in a virtual environment. Spark needs access to Maven on its first run.

From the repository root:

```sh
pip install -r requirements.txt -r data_platform/requirements.txt
python -c "import json; from app.seed import generate; from pathlib import Path; Path('synthetic-orders.json').write_text(json.dumps(generate(), default=str))"
python -m data_platform.pipeline synthetic-orders.json
python -m data_platform.mcp_server
```

The MCP server uses stdio; configure your MCP client to launch the last command with the repository as its working directory. It exposes maintenance_metrics (optionally filtered by property) and rank_properties (urgent, cost or backlog), not arbitrary SQL or write access. The generated lakehouse and source file are local artifacts; do not commit them or supply actual resident/company data.

## Architecture

- Source: JSON snapshot from the existing demo generator.
- Bronze: validated, allowlisted source-contract payload plus source SHA-256. Unlike a production raw landing layer, invalid inputs are rejected before persistence.
- Silver: typed Delta work-order facts, UTC timestamps, unique work-order ID enforced by the existing contract, monetary values converted to decimal.
- Gold: property/category grain; order counts, open orders, urgent open orders and total recorded cost. Reconciliation checks total order counts.
- Serving: atomic latest.json manifest after successful validation and aggregation; MCP reads the published aggregate only.
- Lineage: source hash and publication timestamp; repeat runs overwrite the same content-addressed layer paths. Run one writer at a time.

## Limitations and next steps

This is a local portfolio prototype, not a production-certified data product. No actual Databricks workspace, Unity Catalog, orchestration, property dimension foreign keys, multi-tenant authorization, alerting, or ML feature store is implemented. Gold is demo-validated, not independently certified. Integration tests in CI and the local Copilot interface are implemented. Next: explicit property dimension and referential checks, immutable run staging, governed cloud deployment and production observability.

## End-to-end Copilot walkthrough

After publishing the sample snapshot, start the existing PropertyOps FastAPI app from the same repository root (set PROPERTYOPS_GOLD_MANIFEST to an absolute path if using a nondefault output). Open /copilot/ and choose Published Gold via MCP, then select a question. The server starts the MCP process over stdio and calls rank_properties, which validates and ranks the published Gold manifest. The interface displays the publication timestamp and source hash prefix. If unavailable, it returns an explicit error rather than silently switching sources. Optionally set PROPERTYOPS_OLLAMA_MODEL to a locally installed model for an advisory interpretation. The public static demo does not run Spark, MCP or Ollama. CI includes a real MCP protocol round trip and a Spark/Delta-to-MCP reconciliation against the operational calculation; [The integration run for commit d63d8f4 passed](https://github.com/dgutensohn03/PropertyOps/actions/runs/47243076062). Actual Ollama inference is not part of this test.
