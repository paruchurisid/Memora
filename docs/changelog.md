# Changelog

This records implemented behavior. Proposed features belong in the [build tally](generated/backlog.md).


## 2026-12-04 — Telegram bot: collision alerts

- Behavior: the Telegram bot compares what each workspace member typed in the last 30 minutes with Share notes on (private messages are never read) and, when two people's messages are close in meaning, sends a message naming both and quoting the matching messages. Each pair is announced at most once per cooldown (default two hours). The decision is an embedding similarity threshold, with no model call.
- Code: `examples/telegram_bot/collision.py` (new); `cc_embed.py` gains `pair_similarity` and drops an unused optional pgvector path; `bot.py`, the bot README, and the Telegram entry in `src/memora/static/marketplace.js`. No Memora server code changed.
- Validation: ruff check and format, `pytest -q`, `npm run check`, and `npm test` pass. Tuned on 72 hand-written pairs in three writing styles with the real `bge-small-en-v1.5` model: at the 0.63 default, 23/24 same-task pairs, 11/24 same-area pairs, and 0/24 unrelated pairs are flagged (highest unrelated score 0.585). An end-to-end test against a live Memora app with four simulated members checks that unrelated chats raise no alert, two people on the same problem raise one alert naming them, and the alert is not repeated.
- Operations: reads the server's `data/shared_context.json` directly, so the bot must run on the same machine as the server. New optional `.env` settings: `COLLISION_ALERTS`, `COLLISION_MIN_SIM`, `COLLISION_WINDOW_MINUTES`, `COLLISION_MAX_MESSAGES`, `COLLISION_COOLDOWN_MINUTES`, `COLLISION_SOURCE`. State is stored in the gitignored `data/collision_state.json`.

## 2026-12-02 — Telegram bot: unblock and "already answered" hints

- Behavior: the Telegram bot tracks questions a user asked that look unresolved and sends a message when a teammate's new shared note answers one (`/questions`, `/resolved <id>`). When a user asks something, it first checks existing shared notes and shows a hint if one already covers it. Matching compares embeddings (cosine similarity), not keywords; the local chat model is not used as a judge unless `UNBLOCK_EMBED_JUDGE=1`. Reworded duplicates of a tracked question are dropped, and one note can resolve several questions in a single message.
- Code: `examples/telegram_bot/unblock.py` and `examples/telegram_bot/cc_embed.py` (new), `examples/telegram_bot/bot.py`, `examples/telegram_bot/README.md`, and the Telegram entry in `src/memora/static/marketplace.js`. Embeddings come from the existing `memora.search.SemanticSearch`; no Memora server code changed.
- Validation: ruff check and format, `pytest -q`, `npm run check`, and `npm test` pass. Feature tests ran with the real `bge-small-en-v1.5` model against a live Memora app with Telegram stubbed, once with the bot's model stubbed and once with `llama3.2:3b`; the real-model run is what showed the 3B model emitting reworded duplicate questions. On 10 answering, 10 unrelated, and 5 same-topic-but-not-answering pairs, the 0.55 threshold caught 10/10 answers but fired on 2/10 unrelated and 5/5 same-topic notes.
- Operations: run `uv run memora prepare-search` once to enable embedding matching; without it the bot falls back to keyword matching. New optional `.env` settings: `UNBLOCK_REFRESH_EVERY`, `UNBLOCK_MIN_SIM`, `UNBLOCK_STRONG_SIM`, `UNBLOCK_EMBED_JUDGE`, `UNBLOCK_DUP_SIM`, `ASK_TIME_MIN_SIM`. State is stored in the gitignored `data/unblock_state.json`. No database or migration.

## 2026-11-18 — Memora product marketplace

- Added a responsive `/marketplace` page with searchable, filterable product cards and accessible product details for Folderization, Ticket Response, Slack Bot, and Telegram Bot.
- Linked the Folderization and incident products to their workspace experiences and included local worker commands for the messaging products.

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

## 2026-10-29 — Investigation guidance and fix outcomes

- Added Suggest next steps to the shared ticket AI, with evidence-backed checks informed by reviewed hypotheses and prior attempt outcomes.
- Added structured fix attempts for not-tested, worked, failed, and temporary outcomes, with human-confirmed results, retained timeline history, and version checks.
- Added Compare this fix for a selected AI-reviewed related ticket, highlighting matching evidence, important differences, historical snapshots, and checks before reuse.
- Added attempt HTTP endpoints and the `incident.attempt`, `incident.next_steps`, and `incident.compare_fix` MCP tools. Suggestions remain shared AI guidance; confirmed outcomes and incident decisions remain human actions.

## 2026-10-27 — User notes and reusable organization choices

- Added attributed user notes alongside archive overviews. Accessible shared-chat readers can contribute, authors edit/delete their own notes, and notes inherit archive privacy and participate in search.
- AI summaries and human notes have optional light red/light blue backgrounds. Source labels remain visible with colors off, and the preference persists in the browser. Extractive overviews remain labeled as transcript excerpts.
- Save/import and metadata editing now use existing project/category dropdowns with explicit new-name entry. Permission-filtered choices remain available during search, and capitalization/whitespace variants reuse existing accessible names.
- Verified 21 backend and 13 frontend tests covering note ownership, privacy, persistence, source separation, safe text rendering, color preferences, and organization selection.

## 2026-10-22 — Shared conversation collections

- Added named shared folders inside the conversation library. Teammates can add already shared chats to collections created by another person, preserving each original summary, transcript, and author.
- Collection membership is separate from project/category/tag metadata; one chat can appear in multiple collections. Removing an entry does not delete its source chat.
- Private chats cannot be contributed. Revoking sharing removes all memberships and re-sharing does not restore them automatically. Membership and folder counts persist across restarts.

## 2026-10-21 — Catch-up and related incidents

- Added Catch me up for shared handoffs covering facts, hypotheses, attempted checks, ruled-out ideas, and next steps while preserving drafted questions.
- New tickets automatically compare a shortlist of open/resolved incidents through the configured AI. Results include historical fixes, recurrence cautions, source links, and verification checks.
- Added retryable background review, validated ticket/evidence citations, unavailable-model fallback, and source-change warnings. Previous fixes remain visible after a source ticket reopens.
- Added `incident.catch_up` and `incident.related` MCP tools. Reviewed related summaries can inform ticket chat without importing raw conversations from other incidents.

## 2026-10-08 — Conversation library

- Added a library alongside the live workspace for saved chat snapshots and pasted transcripts.
- Added model-generated summaries with a labeled extractive fallback, automatic topic suggestions, editable projects/categories/tags, full-transcript search, and title/recency sorting.
- Archives start private. Owners explicitly share both summary and transcript with the workspace or revoke access; private data is filtered before search and detail retrieval.
- Archives remain separate from the assistant's shared context. Existing shared-note behavior is unchanged.
- Verified 18 backend tests and 8 frontend tests covering privacy, sharing/revocation, summarizer isolation, persistence, snapshot stability, and safe transcript rendering.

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
