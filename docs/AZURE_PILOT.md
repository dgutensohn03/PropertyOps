# Azure pilot infrastructure — planning and validation only

These Bicep templates are separate building blocks, not a turnkey deployment. No cloud resources are created by GitHub Actions. The free Pages demo remains independent.

## What is included
- Container Apps environment, API container, internal HTTPS ingress by default, Log Analytics, readiness probe and bounded scaling.
- PostgreSQL Flexible Server with private networking, seven-day backup retention and a database.
- Entra bearer-token configuration for API clients.
- Secret parameter for the SQLAlchemy database URL (stored as a Container Apps secret, not Key Vault).

## Before deploying
The network template provides a virtual network, separate delegated Container Apps and PostgreSQL subnets, and a PostgreSQL private DNS zone linked to the network. Use its outputs as inputs to the data and app templates. The Container Apps environment is configured as internal and VNet-integrated. Verify regional support, address ranges, private name resolution, registry access and operator connectivity before deploying. Registry authentication, Key Vault and Application Insights are not yet provisioned. A trusted network-connected operator or job is still required for migrations, database account creation and demo initialization.

Create a fictional-data-only test Entra tenant configuration following SECURITY.md. Browser login is not implemented. Establish least-privilege database roles, run Alembic migrations from a trusted network before application startup, and seed only an empty demo database. Do not use real resident information. Never deploy demo auth mode publicly.

## Validation (no subscription or credentials required)
Install Azure CLI with Bicep, then run:
```sh
az bicep build --file infra/network.bicep
az bicep build --file infra/main.bicep
az bicep build --file infra/data.bicep
```
CI runs compilation only. Compilation is not evidence that Azure accepts the deployment, networking works, or identity is configured. After reviewing the network and completing registry configuration, run an authenticated resource-group what-if with reviewed parameter values before any deployment. Do not pass secrets in shell history or commit parameter files containing credentials.

## Cost and operational safeguards
PostgreSQL, log ingestion, networking and container execution can incur charges. Scale-to-zero does not eliminate database or logging costs. Review regional availability, pricing, budget alerts, backup retention, and teardown plans before provisioning. Obtain explicit approval for any paid deployment. A dedicated disposable resource group is recommended for fictional testing; verify backups before deleting it.

## Remaining gates
Live Entra verification, interactive browser authentication, tenant/property isolation, normalized relational storage, TLS database connectivity, secrets rotation, managed identities, Key Vault, registry integration, monitoring alerts, integration tests and a real deployment review remain outstanding.
