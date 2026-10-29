# Changelog

This records implemented behavior. Proposed features belong in the [build tally](generated/backlog.md).

## 2026-10-29 — Investigation guidance and fix outcomes

- Added Suggest next steps to the shared ticket AI, with evidence-backed checks informed by reviewed hypotheses and prior attempt outcomes.
- Added structured fix attempts for not-tested, worked, failed, and temporary outcomes, with human-confirmed results, retained timeline history, and version checks.
- Added Compare this fix for a selected AI-reviewed related ticket, highlighting matching evidence, important differences, historical snapshots, and checks before reuse.
- Added attempt HTTP endpoints and the `incident.attempt`, `incident.next_steps`, and `incident.compare_fix` MCP tools. Suggestions remain shared AI guidance; confirmed outcomes and incident decisions remain human actions.

## 2026-10-21 — Catch-up and related incidents

- Added Catch me up for shared handoffs covering facts, hypotheses, attempted checks, ruled-out ideas, and next steps while preserving drafted questions.
- New tickets automatically compare a shortlist of open/resolved incidents through the configured AI. Results include historical fixes, recurrence cautions, source links, and verification checks.
- Added retryable background review, validated ticket/evidence citations, unavailable-model fallback, and source-change warnings. Previous fixes remain visible after a source ticket reopens.
- Added `incident.catch_up` and `incident.related` MCP tools. Reviewed related summaries can inform ticket chat without importing raw conversations from other incidents.

## 2026-10-08 — Shared ticket AI

- Added a shared AI conversation inside each incident, with teammate attribution, streamed replies, persisted history, and context links.
- Model context includes this ticket's details, recent updates, and completed exchanges, bounded to the configured context window. Other tickets and private workspace chats are excluded.
- Added `incident.chat` through MCP and a browser streaming endpoint. Concurrent replies, retries, disconnects, and stalled requests retain explicit outcomes without changing human-reviewed decisions.
- Reused the configured AI provider and verified a persisted reply from the local `llama3.2:3b` model in disposable storage.

## 2026-10-08 — Live software incidents

- Added a separate `/incidents` mode with a live timeline, service/severity/owner fields, hypotheses, evidence, actions, and reviewed resolutions.
- Browser participants confirm status and hypothesis reviews; authenticated agents contribute through HTTP or four incident MCP tools. Summaries cite original updates.
- Incident records use a separate, locked, atomically replaced local JSON file. Human changes check the expected version; reopening retains prior resolution history.
- Chat conversations and the memory API retain their existing workflows. The incident guide documents local team visibility and separate backup requirements.

## 2026-09-09 — Engineering documentation platform

- Added a separately deployable, searchable handbook with architecture, code map, integration references, operations, and a 20-item prioritized backlog.
- HTTP schemas and MCP tools regenerate from the code on every build. The code map records symbol locations and the source fingerprint.
- Added a static artifact workflow, documentation contribution guidance, and a protected standalone deployment configuration.
- The docs build uses no live database or agent credentials. Application behavior is unchanged by publishing documentation.

## 2026-09-09 — Neon storage connection

- Migrated the active workspace to Neon PostgreSQL over TLS, preserving 4 events, 2 conflict records, and 22 audit entries at cutover.
- Kept existing Neon Auth tables intact and saved a pre-migration backup and previous runtime selection.
- Verified REST/MCP agreement and private isolation for all three configured identities. Sixteen targeted backend tests and 9 frontend tests passed.
- Neon account CLI initialization remains incomplete; agent-token login remains active.

## 2026-09-09 — Memora 0.2

- Added shared tool activity, identity management, side-by-side conflict review, local semantic/hybrid retrieval, provenance, and temporal revisions.
- Added benchmark history, PostgreSQL persistence, backup/restore, idempotency, and authenticated HTTP MCP.
- Verified 55 backend tests and 9 frontend tests, plus real PostgreSQL and scripted multi-agent protocol flows.
- Small baseline and semantic fixtures reached 100% recall/precision with 0% contamination. These are limited acceptance results, not general accuracy claims.

## Initial MVP

- Introduced JSON-backed memory operations, roles and event ACLs, perspective arbitration, UTC timestamps, a CLI evaluation, and stdio MCP.
- Added the browser console and SDK bridge for inspecting memory/tool responses.
