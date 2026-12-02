# Database operations (fictional prototype)

Use a dedicated local database. Keep the API bound to localhost until authentication and authorization are implemented.

## Upgrade
1. Stop API writes and take a backup.
2. Run `alembic upgrade head` with the correct DATABASE_URL. The baseline adopts existing tables by name and creates missing tables; inspect nonstandard legacy schemas manually first.
3. Run `alembic current` and smoke-test health, dashboard and module reads.
4. Start the API. Compose runs migrations automatically.

## Backup and restore
For the local Compose database, stop the API, then use `docker compose exec -T db pg_dump -U demo -d propertyops -Fc > propertyops.dump`. Protect the file and restore only into a separate test database initially. Verify the restored schema revision, record counts, module revisions and audit entries before switching traffic. SQLite backups should use the SQLite backup API or copy the file while all writers are stopped.

No scheduled backups or cloud resources are created. The audit history is transactional but not tamper-proof; it has no authenticated actor identity yet. Module snapshots are still JSON rather than normalized relational domain tables. Do not use real resident data.
