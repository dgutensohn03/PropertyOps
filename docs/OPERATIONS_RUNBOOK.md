# Operational reliability — 5.0f

The fictional local prototype exposes /livez (process liveness) and /api/health (database readiness). /api/metrics returns process-local counters and mean request duration grouped by method, route template and status. In Entra mode only managers can read metrics. In demo mode all API routes are local-only.

Each response has a server-generated X-Request-ID. The propertyops.http logger emits JSON messages containing timestamps, method, route template, status and duration. Authentication failures, conflicts and server errors receive elevated severity. Request bodies, query strings, tokens and record IDs are intentionally excluded from these events. Container commands disable Uvicorn access logs; configure a log collector/handler for the application logger at INFO. Other framework and platform logs require independent redaction review.

## Incident procedure
1. Check /livez and /api/health separately.
2. Use the request ID to locate the corresponding structured event.
3. Review 401/403 for identity configuration, 409 for concurrent writes, and 5xx for service or database failure.
4. Check database availability and schema revision. Avoid destructive re-seeding.
5. If recovery is necessary, follow DATABASE_OPERATIONS.md and restore into an isolated database first.

Metrics reset on restart and are not aggregated across replicas. Mean duration is not a percentile or service-level objective. Cloud alerts, centralized log shipping, load testing, backup restoration drills and live deployment verification remain pending. No cloud resources are created by this release.
