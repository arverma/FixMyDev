# Recovery and verification

A backup is useful only when it contains the needed state and has a viable restore path. Define backup scope and retention before executing any risky action. Obtain approval for creating a backup containing sensitive data or consuming substantial storage. Do not back up unnecessary credentials, caches or whole home directories. Keep backups local/private (e.g. a user-approved directory with restrictive permissions and an appropriate encryption policy), out of Git and unapproved cloud sync. Check free space for copy, WAL, temp files and restore overhead.

## What to preserve

| Change | Recovery material |
| --- | --- |
| Package removal or upgrade | Versions, package owner, dependency state, compatible installer or reproducible install plan, affected configs |
| Shell config or symlink change | Exact file/link, original permissions, target and previous runtime selection |
| Python migration | Selected distribution inventory, editable/private dependency provenance, affected entry points and configuration; recoverable file backup if warranted |
| Database removal | Application-consistent database backup, schema/roles/configuration as appropriate, owner/version, tested restore plan |
| Editor or browser data | Vendor export or consistent backup of the affected database and any required related state; protect private sessions |
| App migration | Supported data export, user settings and compatible extensions, old version availability and rollback steps |

Do not confuse a package manifest with a full backup, or a successful copy with a tested restore. An old package version might no longer be available from upstream. If the rollback cannot be guaranteed, explain that before approving the change.

## Databases

Prefer the database's supported backup/export mechanism. For PostgreSQL, identify the local instance, data directory, server/cluster version and service state. Use the correct major-version tools; if a logical export is needed, confirm the intended local socket/instance and authorized access before running `pg_dump` or `pg_dumpall`. Preserve roles/configuration if required. Do not start an exposed listener or a service automatically. A physical copy requires a supported backup procedure or a cleanly stopped instance. Validate archive readability, database consistency and restore into an isolated test location when feasible. Never delete the original database directory just because its package was removed.

For SQLite, prefer the supported online backup mechanism or the app's export. See [SQLite backup API](https://www.sqlite.org/backup.html) and [WAL](https://www.sqlite.org/wal.html). A plain file copy while the DB or its helpers are active may lose committed WAL data or be inconsistent. If online backup fails, stop and diagnose. For a cold copy, ensure a clean shutdown, all related processes stopped, no active writers/handles, and that no required WAL/journal state would be omitted; if unsure, defer. Never remove WAL/SHM or force an immutable open of a changing database. Use a private unique backup path, compare copies and run `PRAGMA quick_check;` on the backup in isolation when appropriate. Record if integrity or restore was not verified. A database-only backup may not preserve all application state. Do not inspect conversation rows.

## Stop conditions

Stop before mutation if backup fails, space is insufficient, the owner is unclear, unexpected processes hold the data, planned actions change, the user declines, or a needed dependency/restore path is unavailable. Do not turn a read-only failure into a permission escalation or destructive workaround. Report the blocker and the next narrow diagnostic.

## Verification ladder

1. Re-run the original failing check and confirm the actual target/version/path.
2. Test dependency or data integrity: package checks, linkage checks, backup check, app reopen.
3. Test the user-required workflow: project build, extension behavior, CLI command, or a safe read-only non-production connectivity test. Obtain approval for tests with network or state side effects.
4. Repeat the scoped audit and compare equivalent measurements; record failures and exceptions.
5. Ask the user to confirm app/UI workflows that cannot be inspected directly. Keep rollback materials until the user reviews retention and workflow stability; deletion is a separate decision.

If verification fails, stop, explain and propose a scoped recovery or rollback for approval. Do not overwrite a newer working configuration with an older backup automatically.
