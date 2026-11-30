# Memora

Memora is a local-first team workspace with independent AI chats and one live shared context graph. Each browser joins with a name and owns its conversations; any number of participants can contribute shared notes. It uses Ollama by default, streams replies as they arrive, and stores the workspace locally. The underlying memory API and MCP tools remain available for integrations. See [BUILDOUT_PLAN.md](BUILDOUT_PLAN.md) for the implementation history.

Current implementation and verification status is tracked in [docs/progress.md](docs/progress.md).

## Product marketplace

Visit `/marketplace` to browse Folderization, Nick’s Testing, Slack Bot, and Telegram Bot. The Folderization and incident listings open their workspace experiences; the messaging listings include worker startup commands.

## Automatic Vercel deployments

The application deploys through GitHub Actions after all checks pass: `main`
goes to production and other branch pushes create previews. Configure the three
Vercel GitHub secrets and the application's runtime environment once using the
[Vercel deployment guide](docs/vercel.md). The Vercel runtime stores chats,
identities, wiki state, and memories in PostgreSQL so they survive redeployments.

## Live software incidents

Open **Incidents** in the workspace header, or visit `/incidents`, for a separate software incident mode. Use your existing browser identity or join with your name. Open an incident with its affected service, severity, owner, and initial impact, then contribute updates, hypotheses, evidence links, and actions to its live timeline.

Every incident also has a **Shared ticket AI** conversation. Ask for diagnostic checks, discuss findings, and let another teammate continue the same conversation. Prompts and replies retain their authorship and persist with the ticket. The assistant uses that ticket's details, recent evidence, and previous completed exchanges; private workspace chats and other incidents' raw conversations stay outside its context. The existing configured model powers the conversation, with local Ollama as the default.

Use **Catch me up** to add a shared recap of current impact, confirmed facts, hypotheses, ruled-out ideas, attempted checks, and next steps without losing a drafted question. New tickets automatically check for similar open and resolved incidents in the background. **Similar tickets** shows earlier fixes, related investigations, verification checks, and warnings when an earlier ticket has reopened or changed. Reviewed related-ticket summaries can inform the assistant; other tickets' raw chats remain excluded.

Choose **Suggest next steps** for evidence-backed checks that consider earlier attempts and their outcomes. Record actions under **Fix attempts** as not tested, worked, failed, or helped temporarily, with a result for tested outcomes. **Compare this fix** on an AI-reviewed similar ticket explains what matches, what differs, and what to verify before reuse. Suggestions and comparisons stay in the shared conversation; people confirm what actually happened.

People confirm status changes, review hypotheses with a rationale, and resolve incidents with a root cause and resolution. Reopening preserves the earlier resolution in the timeline. AI agents use existing bearer credentials with the incident HTTP API or the MCP tools `incident.list`, `incident.get`, `incident.create`, `incident.update`, `incident.chat`, `incident.catch_up`, `incident.related`, `incident.next_steps`, `incident.compare_fix`, and `incident.attempt`; they can contribute but cannot confirm human decisions or tested fix outcomes. Summaries cite original incident updates.

Incidents are shared with all joined members and configured integration identities in this local team workspace. They persist separately in `data/incidents.json`, even when the memory backend uses PostgreSQL. Existing memory backup/restore commands do not include this file; preserve it separately while the server is stopped. See [the incident guide](docs/incidents.md) for the workflow, integration examples, and storage boundary.

## Internal documentation platform

The engineering handbook is a separate, searchable site with architecture, operations, generated HTTP/MCP/schema references, a source map, changelog, and a prioritized **20-item backlog** (6 P0, 8 P1, 6 P2).

```sh
uv sync --frozen --extra dev --extra docs
uv run --extra docs mkdocs serve --dev-addr 127.0.0.1:8001
```

For an independently deployable bundle, run `uv run --extra docs mkdocs build --strict` and `uv run --extra docs python scripts/package_docs.py`. The zip under `dist/` includes a standalone authenticated server and setup instructions; it needs neither Memora nor Neon at runtime. `docs.compose.yaml` is a container alternative. See `docs/deployment.md` and `docs/contributing.md` for deployment and ongoing updates. CI generates a fresh documentation artifact on pushes/PRs; it does not publish internal docs publicly.

Edit `docs/backlog.json` for priorities and status, and Markdown guides/changelog alongside behavior changes. API/tool/schema references regenerate from source at every build without reading live configuration or memory data.

## Start the shared workspace

Install [Ollama](https://ollama.com/download) and [uv](https://docs.astral.sh/uv/) if you do not already have them. Download the default local model once:

```powershell
ollama pull llama3.2:3b
```

From this directory, install Memora and start the app:

```sh
uv sync --frozen
uv run memora serve
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and choose your name. **Add chat** creates another independent conversation in this browser. Turning on **Share notes** contributes short notes to the whole team. Each browser sees only its own private conversation history. The graph updates automatically every two seconds, shows all members and their recent contributions, and lets you focus on a member or inspect a note's source turn. No model API key or manually configured workspace token is needed.

Chat history, member names, and browser sessions are saved in `data/shared_context.json`. Global reset is restricted to the authenticated administrator API. Ollama keeps the model warm while the app runs and streams generated text into the chat. Set `OLLAMA_KEEP_ALIVE`, `OLLAMA_NUM_PREDICT`, or `OLLAMA_NUM_CTX` to tune local inference. Set `LLM_PROVIDER` only when intentionally switching away from the local Ollama default.

### Use a team of eight browsers or devices

Run one server on a trusted local network, substituting the server computer's LAN address:

```sh
uv run memora serve --host 0.0.0.0 --public-url http://YOUR-LAN-IP:8000
```

Use **Invite team** to copy that URL. Every teammate opens it in their own browser and chooses a name. Eight browsers create eight independent participants feeding the same graph; they do not need eight servers. Separate tabs in one browser share its identity and owned chat tabs. Shared notes enter everyone's assistant context; private history is excluded. This is a single-server local demo, without separate team rooms or account sign-in. Older two-chat data is preserved during the schema migration.

## KTP wiki workspace

Open [http://127.0.0.1:8000/ktp](http://127.0.0.1:8000/ktp) for KTP conversation suggestions, administrator review, approved Markdown export, and a wiki assistant with source links. Shared KTP user messages become drafts; private messages and unreviewed drafts never enter wiki retrieval. Run `uv run memora ktp-sync` once to import the published wiki and prepare the local embedding model. The server refreshes published content every five minutes.

Approval and publication are separate. The assistant only learns changes confirmed in the deployed wiki. Live wiki source and sidebar installation are deferred; the export flow works independently. See [the KTP workflow guide](docs/ktp-wiki.md) for setup, review access, model configuration, and optional source/widget integration.

## Conversation library

Use **Save current chat** to archive a snapshot, or open **Conversation library →
Import transcript** to paste a conversation from another tool. Archives persist in
the existing local `data/shared_context.json` workspace. Browse by project, topic,
tags, and sharing scope, sort by title or recency, or search the full transcript.
Select an archive to read its overview alongside the original text. The configured
AI model generates a summary and suggests a title and category. If unavailable,
the archive uses labeled excerpts and keyword categorization. Long transcripts
are summarized from their beginning and end with a visible omission notice;
the full original remains available. Categories can be corrected manually.

Every archive starts private to the owning browser session. **Share overview and
transcript with team** explicitly shares the entire snapshot with joined browsers;
**Make private** revokes future library access. Private archives are excluded from
other browsers' search results and detail endpoints. Archives do not enter the
assistant's shared context automatically. Live **Share notes** remains a separate
opt-in feature. Saving captures the chat at that moment; later turns do not change
the archive. Company accounts, project membership, and automatic OpenCode capture
are not yet implemented; this remains a single-workspace local demo.

### User notes and organization choices

Open a saved conversation and use **User notes → Your note → Add note** to add
your own observations alongside its generated overview. Any joined reader of a
shared archive can contribute a note; authors can edit/delete their own notes.
Notes show the author's name and update time, are searchable, and follow the
archive's privacy setting. They do not replace its AI overview or original chat.

The optional **Color-code AI summaries and user notes** checkbox uses light red for
AI summaries and light blue for human notes. Transcript excerpts remain neutral.
Turning colors off preserves source labels; the setting is remembered in that
browser. Save/import and organization editing offer dropdowns for existing
projects and categories, with **Create new** for deliberate additions. Choices
include only accessible archives and standard categories. Capitalization and
extra whitespace reuse an accessible existing name instead of creating a variant.

### Standalone notes and project folders

Use **Conversation library → New note** to create a note that appears as its own
item in the left-hand list alongside saved chats. It starts private and preserves
your original text without calling the AI model. Open it to edit its content/title,
change project/category/tags, or explicitly share it with the team. Notes on
individual chats remain available separately.

Use **New folder** to create a named project folder. Select a folder first to create
a subfolder inside it, or choose the parent with **Inside folder**. New folders
default to private; choose team sharing for a top-level shared folder. Subfolders
inherit their parent's sharing. The folder tree and breadcrumbs navigate levels;
**Rename / move folder** changes a folder's name or parent. Cycles and duplicate
sibling names within the same sharing scope are rejected.

Open any chat/note and choose a destination under **Project folders**. **Add item**
allows multiple folder placements, **Move item here** replaces placements in folders
you can access, and **Remove** only removes a placement. Private items can go in
your private folders, but must be explicitly shared before entering team folders.
Making a shared item private removes it from team folders and other browsers'
private folders, preserving placements in your own private folders. Sharing it
again does not restore removed placements. Team folders can be organized by joined
teammates; source editing remains owner-only. Folders, nesting, and notes persist.

Existing shared collections become top-level team folders without losing their
contents. Project/category labels remain separate metadata and are not converted
automatically into folders. New standalone notes save into the selected private
folder, or All items if no private folder is selected.

### Browsing and moving items

The library uses a folder sidebar and a file-style table. **Home** shows top-level
folders plus chats/notes that have no accessible folder placement. Open a folder
to see its direct subfolders and items. **All items** is a separate cross-folder
view; each row shows its current location. Search finds accessible items across
folders. Selecting an item opens a preview; **Close preview** restores the full list.

Use **Move to…** on any item row, or select multiple checkboxes and use the toolbar
**Move to…**. Choose a folder or **Home (no folder)**. Moving replaces the selected
items' placements in folders you can access, so they disappear from the old folder
and appear in the destination. Batch moves are validated together before applying;
invalid selections leave every item in place. Private items cannot be moved into
team folders until explicitly shared. Existing hidden private placements belonging
to other users are preserved and never revealed.

Drag an item (or selected items) onto a folder in the sidebar or main table to
move it. Drop onto **Home** to remove accessible folder placements. Folders can
also be dragged onto another folder or Home, with cycle and sharing-scope checks.
The older **Add item** control in the preview remains available for deliberate
multiple placements. Saving/importing within a private folder files the new item
there; a private item is never automatically published into a team folder.

**Folder overview** is collapsed below the breadcrumbs to keep the list central.
The color-coding toggle is under **Display and sharing settings**.

### Folder overview, bookmarks, history, and trash

Selecting a folder opens its **Folder overview**: chat/note counts, contributors,
recently updated sources, and pinned source links from the folder and its
subfolders. Items filed in multiple locations are counted once. Expand **Project
notes, decisions, and open questions** to maintain the overview manually; the
description and notes follow the folder's sharing setting. This overview does not
invent decisions with AI, and inaccessible or trashed sources are excluded.

Inside a saved chat, click **Bookmark this exchange**. **My bookmarks** lists your
personal bookmarks and jumps directly to their source exchanges. Bookmarks remain
private to your browser identity and disappear from view if source access is lost.

Owners can open **View version history** on an item, and note authors can open
**Note history** beside their own comments. Earlier content can be restored as a
new revision without changing sharing or folder access. Revisions are author-only
so sharing current content does not expose old private edits. Existing items start
recording revisions on their first edit after this feature; earlier edits cannot
be reconstructed. Source chat transcripts remain immutable.

**Move to trash** soft-deletes an owned chat/note. Deleting a comment also sends it
to its author's trash. **Move folder to trash** hides the folder and its subfolders
without deleting source chats/notes. Use **Trash → Restore** to recover items;
restored chats/standalone notes are private and must be explicitly shared again.
Folder restore recovers the tree, moving it to the top level if its former parent
is unavailable and disambiguating a conflicting folder name. There is no automatic
expiration or permanent-purge action. Bookmarks, revisions, and trash persist with
the existing local workspace data.

## Developer interfaces

For the authenticated memory API and MCP transports, initialize workspace identities once and start Memora:

```sh
uv sync --frozen --extra dev --extra docs
uv run memora init
uv run memora serve
```

The optional multi-agent API demo is `uv run python examples/multi_agent_demo.py`. It uses the separate memory API and writes its data under `data/`. Retrieval evaluations run in disposable storage with `uv run memora evaluate`.

To run the internal documentation wiki, use a third terminal:

```sh
uv run --extra docs mkdocs serve --dev-addr 127.0.0.1:8001
```

Then open `http://127.0.0.1:8001/`. The wiki watches `docs/`, `mkdocs.yml`, and the generated reference sources and rebuilds when they change.

The HTTP service listens on `http://127.0.0.1:8000`; `/` opens the local shared workspace, and `/api` lists integration routes. Shared chats, graph state, and assets work without a bearer token in local mode. The separate memory and MCP integration APIs continue to require an agent token. Stop the foreground server with Ctrl+C.

Without uv: `python -m pip install -e ".[dev]"`, then use `memora` in place of `uv run memora`. `uv.lock` records the tested dependency versions; the official [MCP Python SDK maintenance line](https://py.sdk.modelcontextprotocol.io/v1/) is pinned below version 2.

## Integration APIs

The main browser experience is the local shared workspace above. For developers integrating Memora into another agent or service, the authenticated HTTP/MCP APIs and `/console` management/activity endpoints remain available. Their credentials and access-control model are independent of the local chat workspace. The console endpoints use the same official MCP SDK handlers as external agents and require bearer authentication; a JSON tool argument cannot select another user.

The frontend is served directly by FastAPI, with no separate Node server, external fonts, or client-side build required. CSS adapts to narrow screens. CSP, disabled caching, safe text rendering, and session-generation checks prevent stored markup execution and stale responses repopulating a disconnected session.

## Connect an MCP client

Each stdio process binds to its `MEMORA_TOKEN` identity and revalidates credentials on every call. Use absolute paths in client configuration:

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

On macOS/Linux, the executable is `.venv/bin/python`. Configure a second agent with its own token and the same data directory. Tools are `store`, `retrieve`, `list`, `add_perspective`, `conflicts`, `resolve_conflict`, `archive`, `update_access`, `stats`, `add_sources`, `history`, `lifecycle`, and `activity`, plus `memory.query`, `memory.propose`, `memory.diff`, `memory.commit`, `memory.forget`, `memory.branch`, `memory.merge`, `memory.revert`, and `memory.publish`. All results include structured JSON; list results are wrapped in `{"result": [...]}` by the SDK.

`memora serve` also exposes genuine Streamable HTTP MCP at `http://127.0.0.1:8000/mcp`. Configure the client with `Authorization: Bearer TOKEN`. Each request authenticates independently and validates Host/Origin. This is static bearer authentication, not an OAuth authorization server. No public deployment is included. For remote use, configure a TLS reverse proxy and network restrictions, and set `--public-url https://your-host.example` (or `MEMORA_PUBLIC_URL`) to the external origin. Loopback remains the default.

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
| POST | `/memory/query` | Snapshot-wrapped authorized retrieval with freshness, citations, and conflicts |
| POST | `/memory/propose` | Append an attributed proposal with optional evidence and expected version |
| POST | `/memory/commit` | Owner-reviewed conflict resolution with expected version and rationale |
| POST | `/memory/diff` | Permission-filtered semantic field diff between recorded revisions |
| POST | `/memory/forget` | Owner-authorized payload purge with an auditable tombstone |
| GET | `/memory/retrieve` | `query`, exact `tag`, `context_tag`, `include_archived`, `limit`, `offset` |
| GET | `/memory/list` | Same filters and pagination, without `query` |
| POST | `/memory/perspectives` | `event_id`, `interpretation`, `confidence`, optional `expected_version` |
| GET | `/memory/conflicts` | `event_id` |
| POST | `/memory/resolve` | `event_id`, `perspective_id`, `reason`, `expected_version` |
| POST | `/memory/archive` | `event_id`, `expected_version` |
| POST | `/memory/access` | `event_id`, replacement `access_rules`, `expected_version` |
| GET | `/memory/stats` | No required query inputs |
| GET | `/memory/history` | `event_id` |
| POST | `/memory/sources` | `event_id`, `sources`, `expected_version` |
| POST | `/memory/lifecycle` | `event_id`, `expires_at`, `superseded_by`, `expected_version` |

Store also accepts `sources`, `expires_at`, and a per-user `idempotency_key`. Retrieve additionally accepts `mode=lexical|semantic|hybrid`, `as_of`, `include_inactive`, and `conflicts_only`. Perspectives and resolutions accept `evidence` source references. Management/activity/benchmark APIs are under `/console/agents`, `/console/activity`, `/console/evaluations`, and `/console/storage`; identity mutations and storage details require administration.

All memory routes require `Authorization: Bearer TOKEN`. The brief's `user_id` parameter is optional for compatibility and must match the token's identity. It cannot switch users. Authors and arbitrators always come from authentication. Missing/invalid credentials return 401; insufficient rights return 403; absent and inaccessible events both return 404; stale versions and archived writes return 409; malformed input returns 422. Corrupt/incomplete JSON and lock timeouts return 503.

## Access rules

The identity configuration defines users, maximum roles, trusted teams, and separate administrator IDs. It refreshes dynamically: role changes, disabling, and token revocation apply without restarting processes. Rotated tokens require new client credentials. Administration manages identities but does not bypass event ACLs. Legacy configurations bootstrap the first owner as administrator; explicit `admin_ids` are persisted on management changes. The final active administrator cannot be disabled or removed. Changes use a file lock and atomic replacement and append administrative audit entries without credentials.

| Effective event role | Allowed actions |
| --- | --- |
| Owner | Read, append perspectives/sources, resolve, archive, replace ACL, manage lifecycle |
| Editor | Read and append their own perspectives or sources |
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

Archived events are read-only and excluded by default; use `include_archived=true`. Expired/superseded events are excluded unless `include_inactive=true`. Lifecycle changes require ownership and the expected version, replace both expiry/replacement values (null clears either), and reject replacement cycles. Hidden replacement IDs are not disclosed. Mutations preserve revision snapshots. `as_of` selects what was recorded at a timezone-aware instant while always enforcing current ACLs; it is recorded-time history, not a full bitemporal database. History starts with revisions available to this release.

Default lexical search uses case-insensitive AND matching over content, tags, context, and interpretations. Semantic search uses local CPU embeddings from `BAAI/bge-small-en-v1.5`; hybrid search combines semantic and lexical ranking. Only authorized candidates are embedded/ranked; exact tag/context filters remain hard restrictions. Model files live in `data/models`, and embeddings are cached by content fingerprint. First use downloads the model and can be slow; subsequent inference stays local. Loading failures are explicit. Prepare with `uv run memora prepare-search`. The English model and threshold need broader domain-specific evaluation. Pagination defaults to 100, caps at 1,000, and is not a snapshot across intervening writes.

Sources contain `kind` (`conversation`, `document`, `task`, `url`, `memory`), `reference`, and optional `label`. URL references must be HTTP(S) without embedded credentials and are never fetched automatically. Linked memories require read permission when attached and are filtered again after access changes. Perspectives and arbitration can carry evidence in the same format.

## Persistence and migration

```text
data/
  events.json       # event ID -> event
  conflicts.json    # event ID -> variants, current resolution, arbitration history
  access_log.json   # caller, action, return IDs, access-time decisions, timestamps
  .memora.lock      # cross-process file lock
  .transaction.json # temporary redo journal; replayed after an interrupted commit
```

The JSON backend acquires a process/thread-safe lock, loads current data, and persists transactions using a flushed redo journal and atomic replacements. Separate processes share the local directory without stale caches or lost writes. Interrupted commits replay under the lock; corruption fails closed. Identical stores with the same per-user `idempotency_key` return the original result; different inputs with that key return 409. The console retains a failed attempt's key for retry.

PostgreSQL uses JSONB event/conflict tables and append-only audit records, a workspace advisory transaction lock, and a unique creator/idempotency-key index. Backend selection is `--database-url`, then `MEMORA_DATABASE_URL`, then `data/runtime.json`, otherwise JSON. All processes must use the same configuration/backend. The PostgreSQL adapter still scans a small workspace and serializes transactions; query optimization, audit retention, encryption, multiple workspaces, and automatic adjudication remain future work. Raw storage/configuration and backups are trusted plaintext operator data.

Consistent backups work while the server runs and refuse to overwrite files. Restore requires an empty destination:

```sh
uv run memora backup --output workspace-backup.json
uv run memora restore --data-dir restored-data --input workspace-backup.json
```

Unset `MEMORA_DATABASE_URL` for a fresh JSON restore; supply an empty PostgreSQL DSN to restore there. Separately preserve identity and connection configuration; the export contains memory, conflict/history, and audit state, not credentials. To migrate JSON, stop writers, set `MEMORA_DATABASE_URL` to an empty database, and run `uv run memora migrate --backup pre-postgres-backup.json`. Migration exports first, preserves IDs, refuses to replace existing destination data, and saves local backend selection. Restart all processes afterward. Original JSON remains as an inactive baseline.

This workspace now uses **Neon PostgreSQL** through its TLS-protected pooled endpoint, selected in ignored `data/runtime.json`. Start with `uv run memora serve`; the local portable database is no longer required. Existing Neon Auth tables were preserved. Database credentials authenticate storage; Memora's agent-token authentication remains separate. Neon CLI account setup requires its own browser sign-in or management API key.

The transition exported `data/backups/pre-neon-20260909T215816682292Z.json` and saved the previous runtime configuration alongside it. All 4 events, 2 conflict records, and 22 audit records were compared exactly through direct and pooled Neon connections before selecting the new backend. The reusable `scripts/connect_neon.py` reads a private JSON connection file, inspects both endpoints, and uses `--apply` to back up and migrate into an empty Memora destination. Stop all writers before applying. It preserves unrelated tables and refuses to replace existing Memora data.

The prior local cluster remains under `%LOCALAPPDATA%/Memora/postgres`. For recovery to that baseline, stop writers, start it with `uv run python scripts/setup_local_postgres.py`, and restore the saved pre-Neon runtime selection before restarting Memora. That baseline does not contain writes made after the Neon switch. The original JSON-to-PostgreSQL backup is `data/backups/pre-postgres-20260909T202832.json`. Alternatively, `compose.yaml` provides a local PostgreSQL with a persistent volume on loopback port 55432; set `MEMORA_POSTGRES_PASSWORD` before use.

## Evaluation and tests

```sh
uv run memora evaluate --output evaluation-report.json
uv run memora evaluate --fixture src/memora/fixtures/semantic.json --mode hybrid --output semantic-evaluation-report.json
uv run python examples/buildout_demo.py
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
npm ci
npm test
npm run check
uv build
```

The baseline fixture has eight events, four identities, eight queries, and two conflicting events. The semantic fixture has four paraphrase queries over those eight events. Relevance and allowlists are authored independently of the ACL engine. Both measured 100% recall, 100% precision, 0% privacy leakage, and 25% conflict rate locally. These small acceptance fixtures do not establish general production accuracy. Reports include mean/p95 query latency; cold queries include model initialization. `evaluate --model-dir PATH` selects the model cache. Dashboard benchmarks use disposable fixture storage, then persist caller-scoped reports without importing fixture events.

With `memora serve` running, `examples/buildout_demo.py` starts two real stdio MCP client/server processes, submits competing perspectives, verifies private/activity isolation, resolves through the console bridge, and persists both benchmarks. These are scripted protocol clients, not autonomous LLM sessions.

- Recall: relevant returned event/query pairs divided by labeled relevant pairs.
- Precision: relevant returned pairs divided by all returned pairs.
- Privacy leakage: returned pairs outside that user's independently labeled allowlist divided by all returned pairs, multiplied by 100.
- Freshness: mean hours between event occurrence and retrieval across returned observations.
- Conflict rate: events with two or more perspectives divided by all fixture events, including resolved conflicts.

Every report includes a separate negative control with one injected private event, expected to produce 50% leakage across two returned events. It is excluded from the normal run's leakage percentage. Use `--fixture path.json` to supply your own dataset. Use `--predictions path.json` to score captured result keys against that fixture, for example `{"alice_release": ["release_shared", "bob_private"]}`; omitted queries count as empty results. External predictions do not have trusted freshness measurements. A failed acceptance gate exits 1; configuration errors exit 2.

Live `/memory/stats` uses caller-specific audit observations for leakage and freshness. Its leakage check is an access-time internal consistency check, not independent benchmark ground truth. Recall is `null` without labels; privacy/freshness are `null` without observations. `memora stats` reads the same caller-scoped metrics using `MEMORA_TOKEN`.

Tests cover ACLs, spoofing, teams, revocation, traces, idempotency, historical/provenance privacy, lifecycle, arbitration, crash recovery, concurrent writers, real stdio/HTTP MCP, frontend interactions, and PostgreSQL backup/restore. PostgreSQL tests require `MEMORA_TEST_ADMIN_URL` with permission to create/drop disposable `memora_test_*` databases. CI includes Python 3.11/3.13 on Windows/Linux, frontend tests, and PostgreSQL 17 integration. See the buildout plan for final measured counts.

## Two-week delivery follow-through

The requested MVP is implemented here. For rollout: use days 1–3 to connect the target agents and add real labeled memories, days 4–6 to exercise human arbitration and access reviews, days 7–8 to test backups and expected workspace size, and days 9–10 for acceptance fixes and handoff. The remaining days provide integration buffer. Expand the fixture before treating the demonstrated recall as a production quality target.
