# Optional internal API pilot — deployment review
No deployment is performed automatically. Do not use real resident records.

1. Compile all three Bicep templates and review the local PostgreSQL container smoke test.
2. Review Azure regional availability, subscription budget, resource group, naming and network ranges.
3. Review a resource-group what-if for network.bicep, then provision only with explicit cost approval.
4. Pass the network outputs into data.bicep and review its what-if. Verify PostgreSQL private DNS and connectivity from a trusted network-connected operator.
5. Create separate migration and application database credentials, require verified TLS, run Alembic upgrades, then optionally seed fictional records. Protect credentials; do not commit connection strings.
6. Build and publish an immutable application image to an approved registry. The current app template supports an accessible image; private registry credentials/managed identity require additional configuration.
7. Review app.bicep what-if using appSubnetId, tenantId, apiClientId, image and a secure databaseUrl parameter. Keep the environment internal. Verify identity and the API client flow before accepting traffic.
8. Test liveness, readiness, role enforcement, persistence, private connectivity, logs and recovery. Review backup restoration and teardown before any wider pilot.

The CI smoke workflow creates disposable Docker containers on the runner only. It does not authenticate to Azure, publish an image, or deploy paid resources. No cloud interoperability, live Entra, private-network access or security accreditation is implied. Interactive browser login and property-level authorization remain unfinished.
