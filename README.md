# Memora

A working Python 3.11+ memory layer for multiple agents in one workspace. Memora includes a browser console, **nine MCP tools over stdio**, and **nine authenticated HTTP memory routes**. It stores events, event-wide ACLs, perspective variants, arbitration history, and access timestamps in JSON.

## Quick start

From this directory, with [uv](https://docs.astral.sh/uv/) installed:

```sh
uv sync --frozen --extra dev
uv run memora init
uv run memora evaluate
uv run python examples/multi_agent_demo.py
uv run memora serve
```

`init` creates `memora.local.json` with random tokens for `agent_1`, `agent_2`, and a read-only `viewer`; it refuses to overwrite an existing file. The demo starts two real MCP processes, writes shared and private memories, appends competing perspectives concurrently, and records an arbitration. Its data remains in `data/`. The evaluation uses a disposable directory and never modifies your workspace memories.

The HTTP service listens on `http://127.0.0.1:8000`. Opening `/` shows the memory console. API discovery is available at `/api`. The console shell, static assets, API discovery, and `/health` are unauthenticated; memory data and tool calls require an agent token. Stop the foreground server with Ctrl+C.

Without uv: `python -m pip install -e ".[dev]"`, then use `memora` in place of `uv run memora`. `uv.lock` records the tested dependency versions; the official [MCP Python SDK maintenance line](https://py.sdk.modelcontextprotocol.io/v1/) is pinned below version 2.

## Browser console

Open `http://127.0.0.1:8000/`, choose **Connect agent**, and paste that agent's token from `memora.local.json`. Tokens remain only in page memory; refreshing, switching agents, or disconnecting clears the previous session's memories and response data. The server never sends the identity configuration or tokens to the browser.

- **Memories:** search content and interpretations, filter by exact tag or context, page through accessible events, and inspect perspectives, ACLs, and timestamps. **New memory** stores an event with optional sharing rules and an initial interpretation.
- **Conflicts:** focus on events with multiple interpretations on the current results page, inspect the selected winner, and prepare a resolution with the current event version.
- **Tool explorer:** discover all nine MCP tools, inspect their input schemas, edit JSON arguments, execute a call, and see its full structured result or error. Detail actions prefill the relevant event and perspective IDs.
- **MCP response:** inspect or copy the most recent tool result. Supporting metric refreshes do not replace the result of a write you just performed.

The browser uses an authenticated HTTP bridge to the **same official MCP SDK tool handlers** used by stdio agents. It displays actual `CallToolResult` envelopes, including `content`, `structuredContent`, and `isError`. It does not intercept conversations from external MCP clients or claim to show their historical protocol traffic. `GET /console/identity`, `GET /console/tools`, and `POST /console/call` all require bearer authentication. The bridge binds the SDK server to that identity; a JSON argument cannot select another user.

The frontend is served directly by FastAPI, with no separate Node server, external fonts, or client-side build required. CSS adapts to narrow screens. CSP, disabled caching, safe text rendering, and session-generation checks prevent stored markup execution and stale responses repopulating a disconnected session.

## Connect an MCP client

Each stdio process authenticates once using `MEMORA_TOKEN` and binds every tool call to that agent. Use absolute paths in client configuration:

```json
{
  "mcpServers": {
    "memora-agent-1": {
      "command": "C:/absolute/path/to/Memora/.venv/Scripts/python.exe",
      "args": ["-m", "memora", "mcp", "--config", "C:/absolute/path/to/Memora/memora.local.json", "--data-dir", "C:/absolute/path/to/Memora/data"],
      "env": {"MEMORA_TOKEN": "TOKEN_FOR_AGENT_1_FROM_LOCAL_CONFIG"}
    }
  }
}
```

On macOS/Linux, the executable is `.venv/bin/python`. Configure a second agent with its own token and the same data directory. The MCP tools are `store`, `retrieve`, `list`, `add_perspective`, `conflicts`, `resolve_conflict`, `archive`, `update_access`, and `stats`. All results include structured JSON; list results are wrapped in `{"result": [...]}` by the SDK. MCP is stdio-only in this MVP; `memora serve` exposes the separate REST adapter.

## HTTP example (PowerShell)

Run this in another terminal while `memora serve` is running:

```powershell
$config = Get-Content -Raw ./memora.local.json | ConvertFrom-Json
$token = ($config.users | Where-Object id -eq 'agent_1').token
$headers = @{ Authorization = "Bearer $token" }
$body = @{
  content = 'User requested the release report'
  context_tag = 'shared'
  tags = @('release')
  access_rules = @{ owner = @('agent_1'); editors = @('agent_2'); viewers = @('viewer') }
  perspective = @{ interpretation = 'Routine request'; confidence = 0.9 }
} | ConvertTo-Json -Depth 5
$stored = Invoke-RestMethod http://127.0.0.1:8000/memory/store -Method Post -Headers $headers -ContentType 'application/json' -Body $body
Invoke-RestMethod 'http://127.0.0.1:8000/memory/retrieve?tag=release' -Headers $headers
Invoke-RestMethod 'http://127.0.0.1:8000/memory/stats' -Headers $headers
```

| Method | Route | Inputs |
| --- | --- | --- |
| POST | `/memory/store` | `content`, optional `context_tag`, `tags`, `access_rules`, `perspective`, event `timestamp` |
| GET | `/memory/retrieve` | `query`, exact `tag`, `context_tag`, `include_archived`, `limit`, `offset` |
| GET | `/memory/list` | Same filters and pagination, without `query` |
| POST | `/memory/perspectives` | `event_id`, `interpretation`, `confidence`, optional `expected_version` |
| GET | `/memory/conflicts` | `event_id` |
| POST | `/memory/resolve` | `event_id`, `perspective_id`, `reason`, `expected_version` |
| POST | `/memory/archive` | `event_id`, `expected_version` |
| POST | `/memory/access` | `event_id`, replacement `access_rules`, `expected_version` |
| GET | `/memory/stats` | No required query inputs |

All memory routes require `Authorization: Bearer TOKEN`. The brief's `user_id` parameter is optional for compatibility and must match the token's identity. It cannot switch users. Authors and arbitrators always come from authentication. Missing/invalid credentials return 401; insufficient rights return 403; absent and inaccessible events both return 404; stale versions and archived writes return 409; malformed input returns 422. Corrupt/incomplete JSON and lock timeouts return 503.

## Access rules

The identity configuration defines registered users, their maximum role, and trusted team memberships. Token holders cannot change those memberships via a memory operation. The configuration is loaded on process startup; restart all processes after changing identities, roles, teams, or tokens.

| Effective event role | Allowed actions |
| --- | --- |
| Owner | Read, append perspectives, resolve, archive, replace ACL |
| Editor | Read and append their own perspectives |
| Viewer | Read |

Users configured as viewers cannot write even if an event grants them editor/owner rights. Configured owners and editors may create events and administer events they own; there is **no global owner bypass** of another user's private data. Existing content and perspectives are immutable. An editor contributes a new interpretation with their own identity; they cannot rewrite another agent's view or select a winner.

Context tags have explicit semantics:

- `private`: creator only; grants to other users are rejected.
- `shared`: only explicit ACL principals may access the event.
- `team:research`: members of the configured `research` team implicitly receive read access; explicit ACLs can grant additional roles or invite other registered users. Only members can create an event in a team's context.

ACL principals are user IDs or `team:name`; owners must be individual registered users. Use `team:research`, not the ambiguous `team_research` spelling in the brief. The creator must remain an owner. All perspectives inherit their event's ACL. Per-perspective secrecy is deferred; use separate private events for private interpretations.

HTTP requests are filtered before search and pagination, and conflict reads and aggregate counts use the same access boundary. Stats expose only the caller's accessible event count; `total_events` is intentionally scoped to that caller to avoid revealing other users' activity. The raw data directory and identity file are trusted operator files: agents should receive only their token and server access. File access bypasses application ACLs. Plaintext storage and local HTTP are intentional MVP choices; keep the default loopback binding.

## Perspectives and time

Perspectives have immutable IDs, server-assigned authors, confidence in `[0,1]`, and UTC timestamps. The winner is a **perspective ID**, not an author name, because an author can contribute multiple variants. Arbitration records include winner author, authenticated arbitrator, reason, resolution time, and reviewed event version. Only owners can arbitrate. New evidence clears the current winner and retains every prior resolution in `resolutions`.

Events include `timestamp` (when the event occurred), `created_at`, `updated_at`, `accessed_at`, `archived_at`, `accessed_by`, and `version`. `last_accessed` is retained as an alias. Caller-provided event times must have a timezone and cannot be in the future. Server metadata cannot be supplied by clients. Reads update access metadata without changing the content version. Writes increment the version; arbitration, archive, and ACL replacement require `expected_version`. Appending perspectives can omit it for concurrent additive contributions.

Archived events are read-only and excluded by default. Use `include_archived=true` to read them. Search uses case-insensitive AND matching over content, tags, context, and interpretations; exact tag matching provides deterministic recall. It is lexical retrieval, with no embeddings or semantic relevance model. Pagination defaults to 100 results, maximum 1,000, ordered by creation time and ID. Offset pagination is not a snapshot across intervening writes.

## Persistence and migration

```text
data/
  events.json       # event ID -> event
  conflicts.json    # event ID -> variants, current resolution, arbitration history
  access_log.json   # caller, action, return IDs, access-time decisions, timestamps
  .memora.lock      # cross-process file lock
  .transaction.json # temporary redo journal; replayed after an interrupted commit
```

Each operation acquires a process/thread-safe lock, loads the latest JSON into memory, applies its transaction, and persists changes using a flushed redo journal and atomic file replacements. This refresh on each operation lets separate MCP agent processes share the same local directory without stale caches or lost writes. An interrupted multi-file write is replayed under the lock before another operation. Invalid JSON and missing files fail closed; they are never silently reset. A disk failure during commit can leave an uncertain result for the caller; store requests do not yet have idempotency keys.

This is a small-workspace implementation: reads scan events, auditing grows without rotation, and successful retrievals rewrite JSON. Process-crash recovery is tested; full power-loss durability and cross-machine/network-filesystem locking are not promised. Keep the active data directory on one machine, outside synchronized folders when possible. For backups, stop all processes and copy the entire data directory, including any journal. Do not edit individual data files while the server runs.

The main brief's JSON requirement takes precedence over the later SQLite suggestion. A PostgreSQL migration should replace the storage/service transaction boundary with event, perspective, arbitration, and audit tables plus row locking and version-checked updates. Stable event/perspective IDs, separate transport adapters, and centralized ACL policy keep that migration contained. Encryption, warm/cold tiers, multi-tenancy, automatic adjudication, and external metrics remain deferred.

## Evaluation and tests

```sh
uv run memora evaluate --output evaluation-report.json
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
npm ci
npm test
npm run check
```

The bundled fixture has eight events, four identities, eight queries, private/shared/team cases, and two conflicting events. Relevance and allowed-event labels are explicitly authored in `src/memora/fixtures/demo.json`; the scorer does not call the ACL engine to determine ground truth. The standard run measures 100% recall, 100% precision, 0% privacy leakage, and a 25% conflict rate on this small deterministic fixture. These results do not establish semantic retrieval quality on arbitrary workloads.

- Recall: relevant returned event/query pairs divided by labeled relevant pairs.
- Precision: relevant returned pairs divided by all returned pairs.
- Privacy leakage: returned pairs outside that user's independently labeled allowlist divided by all returned pairs, multiplied by 100.
- Freshness: mean hours between event occurrence and retrieval across returned observations.
- Conflict rate: events with two or more perspectives divided by all fixture events, including resolved conflicts.

Every report includes a separate negative control with one injected private event, expected to produce 50% leakage across two returned events. It is excluded from the normal run's leakage percentage. Use `--fixture path.json` to supply your own dataset. Use `--predictions path.json` to score captured result keys against that fixture, for example `{"alice_release": ["release_shared", "bob_private"]}`; omitted queries count as empty results. External predictions do not have trusted freshness measurements. A failed acceptance gate exits 1; configuration errors exit 2.

Live `/memory/stats` uses caller-specific audit observations for leakage and freshness. Its leakage check is an access-time internal consistency check, not independent benchmark ground truth. Recall is `null` without labels; privacy/freshness are `null` without observations. `memora stats` reads the same caller-scoped metrics using `MEMORA_TOKEN`.

Tests exercise identity spoofing, viewer restrictions, team access, ACL revocation, private metadata isolation, archival, stale arbitration, reopening, persistence restarts, interrupted commits, concurrent writers, HTTP routes, the console SDK bridge, and two actual MCP subprocesses using the official client SDK. Frontend DOM tests cover connecting, safe rendering, creating memories, tool errors, viewer restrictions, and late-response isolation after disconnect. Node dependencies are needed only for frontend tests and formatting. CI is configured for Python 3.11 and 3.13 on Windows and Linux, with a separate frontend test job.

## Two-week delivery follow-through

The requested MVP is implemented here. For rollout: use days 1–3 to connect the target agents and add real labeled memories, days 4–6 to exercise human arbitration and access reviews, days 7–8 to test backups and expected workspace size, and days 9–10 for acceptance fixes and handoff. The remaining days provide integration buffer. Expand the fixture before treating the demonstrated recall as a production quality target.
