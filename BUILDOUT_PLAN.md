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

Implement PostgreSQL transactions behind the storage interface, with tables for events, conflicts, audit records, and metadata; use transaction locking/version checks to preserve existing semantics. Provide explicit JSON-to-PostgreSQL migration, consistent backup export, and restore into an empty target. Add per-user idempotency keys to stores so retries cannot duplicate events. Run concurrent writers and backup/restore against a real PostgreSQL instance when available; retain the JSON backend as an option. Back up the current workspace before migration and switch the local service only after verification.

## 9. Remote MCP and end-to-end integration

Expose a genuine Streamable HTTP MCP endpoint using the official SDK, with per-request bearer authentication, origin/host validation, and the same ACL/tool policy as stdio. Keep loopback as the default; document TLS/reverse-proxy requirements for remote use rather than publish private memories. Exercise initialization, tool discovery, writes, conflicts, and token revocation with the official HTTP MCP client. Run two real agents against the shared service, show their activity, and verify a conflict can be resolved through the console API.

## Execution order and release checks

1. Extend compatible models/storage, identity management, and tool instrumentation.
2. Add provenance, temporal revisions, idempotency, semantic ranking, and evaluation persistence.
3. Expose management/HTTP MCP APIs and build console views/forms.
4. Exercise real PostgreSQL and embedding integrations; migrate a backed-up workspace where supported.
5. Run backend, frontend, protocol, privacy, concurrent-write, and packaging checks; update README and this file with measured outcomes and any remaining environment limitations.

## Execution record

Implementation in progress. Results and concrete limitations will be recorded after validation.
