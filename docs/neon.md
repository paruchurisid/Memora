# Neon storage

## What is connected

The current workspace selects Neon PostgreSQL through `data/runtime.json`. Application traffic uses a pooled TLS connection. The migration used a direct endpoint for setup and import, verified state through both endpoints, and preserved the existing `neon_auth` tables.

The migration transferred 4 events, 2 conflict records, and 22 audit entries at cutover. These are historical migration counts, not live dashboard values. Ongoing reads and tools add audit entries.

## Separate credentials

| Credential | Purpose |
| --- | --- |
| PostgreSQL connection URL | Read/write the database as its configured role |
| Neon management API key or CLI browser sign-in | Manage projects, branches, and services |
| Memora agent token | Authenticate memory operations and enforce event ACLs |
| Neon Auth application session | Human application sign-in; not currently integrated with Memora |

Never use a database URL as a Neon API key or an agent token. The CLI account setup remains incomplete following a plugin-install error and browser sign-in timeout.

## Reusable setup helper

Create a private JSON file containing `database_url`, then inspect it without importing:

```sh
uv run python scripts/connect_neon.py --connection-file data/neon-target.json
```

With all writers stopped, add `--apply` to back up and migrate the active store. The target must have no existing Memora records; unrelated tables are preserved. Credentials are read from the private file and not printed.

The previous runtime configuration is saved beside the pre-Neon backup. Recover using the [operations runbook](operations.md), accounting for all writes since the switch.

## Next work

Prioritize versioned schema migrations and indexed query execution. Human sign-in is separate backlog work. Do not create new projects or replace identity tables simply to connect the existing database.
