# Data model and lifecycle

See the [README entity diagram](../README.md#data-model) for persisted tables. `work_orders` holds the validated base record; `work_order_details` adds JSON-encoded operational details; `maintenance_history` records actions, including removal. `technician_profiles` stores profile overrides/tombstones keyed by name. `module_snapshots` stores typed JSON for maintenance, resources and planning. `module_audit` references the module by SQL foreign key and has a unique module/revision constraint.

Property identifiers and fictional residents are generated from the dataset rather than normalized SQL entities. Technician names are immutable assignment keys. Asset/vendor and module property/technician checks are application-level checks, not a complete concurrent relational integrity guarantee. A real deployment needs stable IDs, tenant/property isolation, normalized domain tables, foreign keys, decimal currency and native timezone-aware timestamps.

## Writes
1. Validate the request and business relationships.
2. Apply an order transaction or compare the module revision.
3. Commit module data and audit event together; reject stale revision with 409.
4. Re-fetch on conflict. Static demo storage is browser-local and has no server transaction boundary.

See [API walkthrough](PORTFOLIO_GUIDE.md), [database operations](DATABASE_OPERATIONS.md) and [security](SECURITY.md).
