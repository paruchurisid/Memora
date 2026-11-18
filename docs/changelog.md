# Changelog

This records implemented behavior. Proposed features belong in the [build tally](generated/backlog.md).

## 2026-11-07 — Folder-first library and direct movement

- Replaced the large card/filter layout with a compact folder sidebar, direct-child folder browsing, and a file-style table showing owner, location, sharing, and modification date.
- Home now contains unfiled items; All items remains a separate cross-folder view. Item previews open on demand, and overview/settings are collapsed to keep browsing central.
- Added row-level Move to, multi-select batch moves, drag-and-drop onto folders/Home, and an explicit no-folder destination. Moves replace accessible placements and never publish private items.
- Added an atomic bulk-move API with authorization and sharing validation before any placement changes.
- Verified 30 backend tests and 20 frontend tests, plus a disposable browser check moving a chat from Home into a nested folder.

## 2026-11-04 — Folder overview, bookmarks, history, and trash

- Added permission-filtered folder overviews with recursive item counts, recent sources, pinned links, and team-maintained descriptions/decisions/open questions.
- Added personal bookmarks on chat exchanges with direct source navigation.
- Added author-only record/comment revisions and restore-as-new-version, without restoring sharing or folder permissions.
- Added recoverable trash for owned library items, authored comments, and folder trees. Folder removal preserves source items; restored library items default to private.
- Verified 29 backend and 18 frontend tests including privacy, source-access revocation, revision isolation, nested restore, bookmark jumps, overview edits, and existing library/workspace behavior.

## 2026-11-04 — Standalone notes and nested project folders

- Added standalone user-authored notes as independent library items, with original-text editing, search, private defaults, explicit sharing, and folder placement.
- Extended collections into private/team project folders with subfolders, breadcrumb navigation, rename/reparent controls, and item add/move/remove actions. Legacy collections remain top-level team folders.
- Enforced folder access, inherited subfolder sharing, duplicate sibling names, cycle prevention, and private-source isolation. No folder action automatically shares an item.
- Verified 23 targeted backend tests and 15 frontend tests covering persistence, privacy, standalone-note editing, folder hierarchy, renaming, moving, and existing library/workspace behavior.

## 2026-10-27 — User notes and reusable organization choices

- Added attributed user notes alongside archive overviews. Accessible shared-chat readers can contribute, authors edit/delete their own notes, and notes inherit archive privacy and participate in search.
- AI summaries and human notes have optional light red/light blue backgrounds. Source labels remain visible with colors off, and the preference persists in the browser. Extractive overviews remain labeled as transcript excerpts.
- Save/import and metadata editing now use existing project/category dropdowns with explicit new-name entry. Permission-filtered choices remain available during search, and capitalization/whitespace variants reuse existing accessible names.
- Verified 21 backend and 13 frontend tests covering note ownership, privacy, persistence, source separation, safe text rendering, color preferences, and organization selection.

## 2026-10-22 — Shared conversation collections

- Added named shared folders inside the conversation library. Teammates can add already shared chats to collections created by another person, preserving each original summary, transcript, and author.
- Collection membership is separate from project/category/tag metadata; one chat can appear in multiple collections. Removing an entry does not delete its source chat.
- Private chats cannot be contributed. Revoking sharing removes all memberships and re-sharing does not restore them automatically. Membership and folder counts persist across restarts.

## 2026-10-08 — Conversation library

- Added a library alongside the live workspace for saved chat snapshots and pasted transcripts.
- Added model-generated summaries with a labeled extractive fallback, automatic topic suggestions, editable projects/categories/tags, full-transcript search, and title/recency sorting.
- Archives start private. Owners explicitly share both summary and transcript with the workspace or revoke access; private data is filtered before search and detail retrieval.
- Archives remain separate from the assistant's shared context. Existing shared-note behavior is unchanged.
- Verified 18 backend tests and 8 frontend tests covering privacy, sharing/revocation, summarizer isolation, persistence, snapshot stability, and safe transcript rendering.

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
