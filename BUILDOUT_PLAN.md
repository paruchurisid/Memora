# Memora buildout plan

This expands the existing local console and preserves its event ACLs, JSON compatibility, and stdio MCP clients. Each item below includes a concrete implementation and an acceptance check. No external messaging, public deployment, or paid model service is required.

## 1. Live agent activity

Instrument the shared MCP tool dispatch path so console, stdio, and HTTP MCP clients produce one persistent call history. Record tool, caller, duration, status, related event IDs, and result. Show a polling activity feed with filters and an expandable response. Before returning history, re-check current event permissions; a caller cannot recover revoked/private content through old results. Never log bearer tokens. Empty/error calls are visible only to their caller. Validate with two real agent processes, cross-user private reads, and ACL revocation.

## 2. Agent management

Add a separate workspace-administrator capability that does not bypass event ACLs. Support creating identities, changing roles and trusted teams, rotating tokens, and disabling agents. Return newly issued tokens only at issuance; list views never expose them. Persist atomic configuration changes and refresh identity configuration in every process. Revalidate long-lived MCP sessions so revocation takes effect without a server restart. Prevent disabling the final administrator. Add console management forms and tests for privilege escalation, rotation, revocation, and persistence.

## 3. Conflict review

Add a side-by-side review form with confidence, authorship, timestamps, attached evidence, and arbitration history. Let owners select a perspective and supply an explanation without editing JSON. Use expected versions, retain prior decisions, and reopen conflicts on new evidence. Attach source references as evidence. Verify editor/viewer restrictions and stale decisions.

## 4. Semantic search

Add local CPU sentence embeddings and hybrid ranking alongside existing exact lexical/tag retrieval. Download the model once; memory content stays local. Embed only authorized candidate events, cache by content fingerprint, and expose mode and relevance scores. Keep exact tags as hard filters. Evaluate paraphrase retrieval separately from the original tag benchmark, including a private event that would otherwise rank highly. Report unavailable model dependencies explicitly rather than silently claiming semantic results.

## 5. Provenance

Add typed source references for conversations, documents, tasks, URLs, and other memories. Support adding provenance with a version check and surface references in the detail view. Validate URLs, never fetch sources automatically, and require access to linked memories. Filter memory links again when reading after revocation. Include evidence references on perspectives and decisions, with tests for reference leakage and unsafe links.

## 6. Temporal behavior

Add expiry and supersession, plus immutable revision snapshots for content changes. Provide history and an `as_of` retrieval option answering what was recorded at a given time, while always applying current ACLs. Distinguish recorded time from event occurrence time. Expired/superseded memories are omitted by default but inspectable explicitly. Require ownership/version checks for lifecycle changes; prevent supersession cycles. Verify expiry boundaries, historical snapshots, and current-permission enforcement.

## 7. Evaluation dashboard

Persist named benchmark runs with recall, precision, leakage, conflict rate, freshness, duration, and per-query results. Expose the bundled benchmark and semantic benchmark through the console, with trend comparison and run details. Keep benchmark fixtures isolated from live memories and label them clearly. Include a privacy negative control, never invent measurements, and prevent overlapping expensive runs. Verify history persistence and failed gates.

## 8. Durable storage

Implement PostgreSQL transactions behind the storage interface, with JSONB tables for events (including metadata), conflicts, and audit records; use transaction locking/version checks to preserve existing semantics. Keep local connection selection in the runtime configuration file. Provide explicit JSON-to-PostgreSQL migration, consistent backup export, and restore into an empty target. Add per-user idempotency keys to stores so retries cannot duplicate events. Run concurrent writers and backup/restore against a real PostgreSQL instance when available; retain the JSON backend as an option. Back up the current workspace before migration and switch the local service only after verification.

## 9. Remote MCP and end-to-end integration

Expose a genuine Streamable HTTP MCP endpoint using the official SDK, with per-request bearer authentication, origin/host validation, and the same ACL/tool policy as stdio. Keep loopback as the default; document TLS/reverse-proxy requirements for remote use rather than publish private memories. Exercise initialization, tool discovery, writes, conflicts, and token revocation with the official HTTP MCP client. Run two real agents against the shared service, show their activity, and verify a conflict can be resolved through the console API.

## Execution order and release checks

1. Extend compatible models/storage, identity management, and tool instrumentation.
2. Add provenance, temporal revisions, idempotency, semantic ranking, and evaluation persistence.
3. Expose management/HTTP MCP APIs and build console views/forms.
4. Exercise real PostgreSQL and embedding integrations; migrate a backed-up workspace where supported.
5. Run backend, frontend, protocol, privacy, concurrent-write, and packaging checks; update README and this file with measured outcomes and any remaining environment limitations.

## Execution record

Completed locally on September 9, 2026, as Memora 0.2.0.

| Plan | Delivered and checked |
| --- | --- |
| Live activity | Persistent tracing shared by all three MCP entry points; agent/tool filters and response inspection; current-ACL redaction verified in backend and frontend tests. Two real stdio agents produced visible shared activity while private responses stayed hidden. |
| Agent management | Atomic persisted create/update/disable/rotation, separate administrator capability, last-admin protection, dynamic reauthentication, and one-time token display. Revocation and rotated console sessions covered by tests. |
| Conflict review | Side-by-side form, winner/reason/evidence, version checks, history, and reopening. Frontend form submission tested; the integration demo recorded a decision through the console bridge. |
| Semantic search | Actual local BGE embeddings downloaded and executed; lexical, semantic, and hybrid modes with ACL-first candidates. Four paraphrase queries reached 100% recall and precision with 0% contamination. |
| Provenance | Typed sources and evidence, safe URLs, linked-memory permission checks and post-revocation filtering, console source form. Privacy cases passed. |
| Temporal behavior | Revision snapshots, recorded-time retrieval, expiry, supersession and cycle prevention, current-ACL historical reads, console history/lifecycle forms. Boundary and access tests passed. |
| Evaluations | Two isolated benchmark types, persistent caller-scoped reports, query results, latency, comparison, and injected-leak negative control. Both demo runs are saved in the live console. |
| Durable storage | Real PostgreSQL 17.11 on loopback; concurrent-write/idempotency and backup/restore integration tests passed. Existing two-event workspace migrated with IDs preserved and a prior backup; JSON remains supported. |
| Remote MCP/integration | Official SDK Streamable HTTP endpoint at `/mcp`, 13 tools, per-request bearer identity, Host/Origin validation, and revocation exercised by the official client. Two stdio clients contributed perspectives to the same PostgreSQL workspace. |

Final local verification:

- **55 backend tests passed**, including the two real PostgreSQL integration tests and HTTP MCP integration.
- **9 frontend interaction tests passed** using jsdom, covering activity redaction, management/token dismissal, benchmark rendering, conflict review, and session isolation. No visual browser QA was performed.
- Ruff lint/format checks, JavaScript syntax checks, and wheel/source-distribution builds passed.
- Live service returned version 0.2.0, 12 memory routes, 13 MCP tools, PostgreSQL storage, two saved benchmark runs, and HTTP 200 for the console and new frontend module.
- Baseline: 8 labeled queries / 15 relevant returns; semantic: 4 paraphrase queries / 4 relevant returns. Both: **100% recall, 100% precision, 0% privacy leakage, 25% conflict rate**. The separate negative control detected its injected private event (50% contamination among two returns).

Artifacts and operation:

- Plans: this file; runbook/client setup: `README.md`.
- Reproducible integration: `examples/buildout_demo.py` (requires the HTTP service).
- Captured benchmark reports: `evaluation-report.json` and `semantic-evaluation-report.json`.
- Original workspace backup: `data/backups/pre-postgres-20260909T202832.json`; completed workspace export: `data/backups/buildout-0.2-complete.json`.
- Active backend selection: `data/runtime.json`; PostgreSQL cluster and connection file: `%LOCALAPPDATA%/Memora/postgres`. Run `uv run python scripts/setup_local_postgres.py` after a machine restart, then `uv run memora serve`. The database was started portably because Docker's daemon was unavailable; `compose.yaml` is an alternative.
- Local console: `http://127.0.0.1:8000/`. Connect with an existing token; `agent_1` is the initial administrator. Tokens are not embedded in public assets or reports.

Limits remain explicit: benchmark fixtures are small and do not establish general retrieval quality; the two agents are scripted real MCP clients rather than autonomous LLM sessions. PostgreSQL still scans and serializes a single small workspace. Authentication uses static bearer tokens, with no OAuth authorization server or public/TLS deployment. Recorded-time history is not a full bitemporal model. Storage and operator backups remain plaintext; audit retention and database query optimization are future work. All nine planned local features are implemented; these limits do not silently substitute mock services for the database, embeddings, or MCP integration.

## Neon follow-up — September 9, 2026

At the user's request, the active storage backend was migrated from the local PostgreSQL to their supplied Neon database. The migration backed up and preserved all 4 events, 2 conflict records, and 22 audit entries, verified exact state through direct and pooled TLS connections, and left existing `neon_auth` tables untouched. The private connection and active runtime files are git-ignored. The console identifies the provider as Neon PostgreSQL.

All three configured identities were checked against the live REST and official HTTP MCP clients: results agreed, private memories stayed isolated, and tool audit writes were confirmed in Neon. Sixteen targeted API/console/PostgreSQL tests passed, including a new migration test proving unrelated tables survive and a nonempty destination is rejected without changing backend selection. `scripts/connect_neon.py` and the README describe the repeatable migration and recovery paths.

Neon CLI initialization was attempted but its Codex plugin installer failed. A separate browser authentication flow timed out without completion; account setup still needs the account holder to sign in. The provided PostgreSQL URL is a database credential, not a Neon management API key. Agent-token login remains active; managed Neon Auth login has not been added to the console.
