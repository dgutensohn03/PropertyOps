# Security foundation — fictional single-portfolio prototype

The static GitHub Pages demo remains public and uses fictional data. The default API mode is unauthenticated and must remain local.

## Optional Entra API client configuration

Create a single-tenant Microsoft Entra API application with v2 access tokens, expose a delegated scope named access_as_user, and define user app roles PropertyOps.Manager, PropertyOps.Supervisor and PropertyOps.Analyst. Assign roles to test users in the enterprise application. Configure a separate client registration to request delegated access to this API. Obtain a delegated access token using an approved OAuth client and consent flow; do not use ID tokens. Set PROPERTYOPS_AUTH_MODE=entra, ENTRA_TENANT_ID and ENTRA_API_CLIENT_ID (GUIDs), run alembic upgrade head, and start the local API. Send Authorization: Bearer <access-token> from the client. Never commit tokens. No actual Entra tenant or application has been provisioned or tested.

Tokens are validated against the configured tenant's signing keys, issuer, API audience, expiration, version and delegated scope. All API data endpoints require an allowed app role; health is public. Managers can write all modules, supervisors can write work orders and maintenance snapshots only, analysts are read-only. All three can read the entire fictional portfolio. Technician access is deliberately not enabled because assignment-level checks are not implemented. The browser's role switch is a demo presentation feature, not an authorization control.

## Remaining gates

Interactive OAuth login and secure token handling in the frontend, per-property and tenant authorization, normalized domain records, actor attribution for work-order and technician changes, rate limits, TLS, identity-provider integration testing, request-size limits, monitoring, secret management, and security review are required before a real deployment. Never expose unauthenticated demo mode to the internet or import real resident data. The API-client authentication tests inject a test verifier; they do not establish live Entra interoperability.
