# Architecture

## Request path

```text
Browser console ── authenticated SDK bridge ─┐
Stdio MCP client ── bound token identity ────┼─ tool handlers ─┐
HTTP MCP client ── per-request bearer auth ─┘                 │
HTTP REST client ── FastAPI authentication ───────────────────┤
                                                            ↓
                                                  MemoryService
                                             ACL / version / lifecycle
                                             search / evidence filtering
                                                            ↓
                                                  Storage transaction
                                              JSON journal | PostgreSQL
```

## Responsibility boundaries

| Component | Responsibility |
| --- | --- |
| `api.py` | REST, console APIs, static console, errors, HTTP headers, MCP app lifespan |
| `mcp_server.py`, `remote.py` | Official SDK tools and stdio/HTTP identity binding |
| `console.py`, `protocol.py` | SDK bridge, response envelopes, common tool tracing |
| `auth.py` | Principal lookup, current credentials, roles, team membership, administration |
| `service.py` | Event policy, revisions, arbitration, provenance filtering, retrieval and audit observations |
| `models.py` | Request validation, source references, identity and input types |
| `storage.py`, `postgres.py`, `runtime.py` | Transactions, export/import, backend selection |
| `search.py` | Local embedding model and bounded content cache |
| `evaluation.py`, `benchmarks.py` | Independent labels, metrics, isolated runs and persisted reports |

Use the [code map](generated/code-map.md) for current symbol names and lines.

## Storage semantics

JSON operations acquire a cross-process file lock and replay a redo journal after interrupted commits. PostgreSQL uses JSONB collections and a workspace advisory transaction lock. Both present the service with a consistent state dictionary for each transaction.

The adapter currently loads the entire workspace, including audit history. PostgreSQL adds durability and transactional consistency, but this implementation does not yet provide efficient large-scale query execution. [MEM-105](generated/backlog.md#mem-105) covers database-side filtering and pagination.

## Trust boundaries

Transport identity is authoritative. A `user_id` argument cannot impersonate someone else. Event ACLs apply to memory reads, search candidates, linked evidence, historical views, and activity responses. Administrator capability controls identity management; it is not an event read override.

Local identity files, connection settings, database accounts, and backups are privileged operator material. The docs builder uses an isolated synthetic identity and temporary JSON store; it never connects to the active backend.

## Deployment surfaces

The Memora service and console share port 8000. Documentation is a separately built static site with no runtime dependency on Memora, Neon, model files, or agent credentials. Release them independently from the same source repository.
