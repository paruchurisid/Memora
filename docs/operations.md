# Operations runbook

## Start and verify

```sh
uv run memora serve
```

`/health` checks process availability; it is not a database readiness probe. Verify authenticated `/memory/list` and a real MCP call when diagnosing backend health. Inspect provider information in the Agents view as an administrator.

## Common failures

| Symptom | Response |
| --- | --- |
| 401 | Confirm assigned token, disabled status, and whether credentials were rotated |
| 403 | Check role, ownership, or separate administrator capability |
| 404 for a memory | The event is missing or inaccessible; both intentionally look identical |
| 409 | Reload the event/version; check archive status, idempotency inputs, or an active benchmark |
| 422 | Compare inputs with generated request schemas |
| 503 storage | Check network, private DSN configuration, database availability, and locks; do not reset data |
| Semantic model unavailable | Run `memora prepare-search`; verify model cache access and disk space |
| Empty retrieval | Check identity, context/tag, archive/expiry/supersession, and query mode |

## Back up

```sh
uv run memora backup --output workspace-backup.json
```

Exports are consistent and refuse to overwrite existing files. Keep backups in protected storage. They contain memories and audit content, but not identity credentials; separately preserve identity and connection configuration.

## Restore

Restore into an empty destination, verify it, then switch the active backend. Do not overwrite the only working copy.

```sh
uv run memora restore --data-dir recovered-data --input workspace-backup.json
```

Unset `MEMORA_DATABASE_URL` when the destination should be fresh JSON. Supply an empty database DSN for a PostgreSQL restore. Restore drills and scheduled off-host backups are not automated yet.

## Migration and rollback

Stop API and agent writers before changing backends. Export a backup, migrate via the direct database endpoint, compare state, select the pooled endpoint for application traffic, and restart all processes. The Neon migration helper implements this sequence and refuses a nonempty Memora target. The old local database is a pre-cutover baseline; it does not automatically receive subsequent writes.

## Credential handling

Connection files and local identities are git-ignored. Never add them to an image or documentation artifact. Rotate credentials through their issuing system, then restart or reconfigure affected clients. Database credentials do not grant Neon management API authentication.
