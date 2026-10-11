# Changelog

This records implemented behavior. Proposed features belong in the [build tally](generated/backlog.md).

## 2026-10-10 — iMessage agent pilot

- Added a Blooio v4 webhook and durable reply worker using the configured chat model.
- Added private per-chat history, sender allowlisting, signed webhook verification,
  duplicate suppression, and bounded retries with stable outbound idempotency keys.
- Added setup and operational guidance. Live use requires a provisioned number,
  provider credentials, and an HTTPS webhook; group chats and media are unsupported.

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
