# Implementation progress

This is the current handoff record for the local Memora workspace and its developer interfaces. The Python/FastAPI service provides browser-owned team chats and a central shared graph alongside authenticated HTTP/MCP integrations and the documentation platform described in `BUILDOUT_PLAN.md`.


## Product marketplace (2026-11-18)

- Added a responsive `/marketplace` page with product search, category filters, and accessible detail dialogs for Folderization, Ticket Response, Slack Bot, and Telegram Bot.
- Added workspace navigation, direct links into the conversation library and incident workspace, and local startup commands for the Slack and Telegram workers.

## Folder-first organization (2026-11-07)

- The library now has a compact folder sidebar, direct-child folder navigation, breadcrumbs, and file-style rows with explicit locations. Home contains unfiled items; All items provides the separate global view. Reading opens an optional preview.
- Row-level and bulk Move to actions support folder destinations and Home (no folder). Item/folder drag-and-drop provides direct rearrangement. Movement replaces accessible placements while preserving private permissions and other users' hidden organization.
- Atomic batch validation rejects private-to-team or unauthorized moves before changing any item. Existing multi-placement data is preserved until deliberately moved.
- Validation: **30 targeted backend tests and 20 frontend tests passed**. A disposable browser session confirmed a chat disappears from Home after moving and appears inside the destination subfolder. Preview data was isolated from the real workspace.

## Folder overview, bookmarks, revisions, and trash (2026-11-04)

- Folder overviews deduplicate accessible descendant items and show contributors, recent sources, pinned links, and editable project descriptions/decisions/open questions. Decisions are maintained by people and are not invented by a model.
- Chat-exchange bookmarks are personal and follow current source permissions; bookmark links navigate to the original exchange.
- Owners/authors can view and restore record or comment revisions. History is excluded from ordinary reads/search and is not shared with current-content viewers. Revisions start with creation or the first edit of legacy items.
- Recoverable trash supports library records, comments, and folder trees. Source items survive folder deletion. Record restore is private; nested folder restore handles missing parents and conflicting sibling names.
- Validation: **29 backend tests and 18 frontend tests passed**, covering permissions, revocation, persistence, author-only histories, trash/restore, overview pinning, and bookmark navigation. Existing pre-feature edits cannot be reconstructed; permanent purge is not implemented.

## Standalone notes and nested project folders (2026-11-04)

- Standalone notes appear beside chats in the library list. Notes start private, bypass the model, retain original text, and support editing, search, explicit sharing, comments, and folder organization.
- Nested private/team folders include a tree, breadcrumbs, create/rename/reparent controls, and item add/move/remove actions. Existing collections migrate as top-level team folders on read, preserving their contents.
- Subfolders inherit sharing; private folder names/memberships/counts are filtered by ownership. Private items cannot enter team folders. Source revocation removes inaccessible placements while preserving the owner's private organization.
- Validation: **23 targeted backend tests and 15 frontend tests passed**, covering author permissions, persistence, note editing, private folder isolation, cycle rejection, nested navigation, and legacy behavior.

## Investigation guidance and fix outcomes (2026-10-29)

- Added Suggest next steps and Compare this fix as shared, attributed AI exchanges with canonical server instructions. Suggested checks consider reviewed hypotheses and recorded outcomes; a selected earlier fix is evaluated against current evidence and historical snapshot warnings.
- Added structured fix attempts with not-tested, worked, failed, and temporary outcomes. People report tested results; agents can propose untested actions. Outcome changes retain prior timeline entries, require the current incident version, and are blocked until a resolved ticket is reopened.
- Existing free-form action entries remain available without inferred outcomes. Attempt records and contextual AI replies persist in the existing incident file; they do not execute fixes, change status automatically, or import private conversations.
- Added attempt HTTP routes and `incident.attempt`, `incident.next_steps`, and `incident.compare_fix` MCP tools. MCP now exposes 32 tools; outcome confirmation remains a human browser action.
- Verification: **282 Python tests passed, 3 environment-dependent PostgreSQL tests skipped; 52 frontend tests passed**. Changed-file Ruff/format, frontend syntax/Prettier, strict documentation build, and documentation artifact checks passed. Disposable local Ollama requests saved both guidance types without changing incident decisions or attempt outcomes. Long-context and interrupted-reply retries have regression coverage. The code knowledge graph was updated. Browser policy prevented visual review; model-generated guidance still requires checking against its linked sources.

## User notes and organization choices (2026-10-27)

- Added human-authored notes with contributor attribution, edit/delete controls, and inherited archive visibility. Notes remain separate from generated summaries and source transcripts, and are included in authorized search.
- Added optional light red AI / light blue human color coding with persistent browser preference and source labels that remain readable with colors disabled. Extractive fallback text remains distinctly labeled.
- Added reusable project/category selection on save/import and edit. Choices are permission filtered and independent of current search results; new-name entry is explicit and case/whitespace variants reuse existing accessible names.
- Validation: **21 targeted backend tests and 13 frontend tests passed**. Coverage includes note author permissions, private search isolation, revocation, persistence, color toggles, safe imported text, dropdown reuse, and explicit new names.

## Shared conversation collections (2026-10-22)

- Added shared collection creation, folder browsing/filtering, and add/remove controls for already shared chats. Any joined teammate can contribute to another teammate's collection while source editing remains owner-only.
- Private records cannot enter collections. Revocation atomically removes their memberships, and re-sharing requires explicit re-addition. Collection removal preserves source transcripts.
- Added cross-browser integration coverage for two authors contributing to one collection, private-ID spoofing, persistence, count isolation, revocation, and duplicate additions; frontend coverage checks collection creation, filtering, contributions, private guards, and safe names.

## Catch-up and related tickets (2026-10-21)

- Added a shared Catch me up action with canonical handoff sections, cited context, and preservation of unsent custom questions.
- Added automatic AI review of a local shortlist of related open/resolved incidents on ticket creation, plus manual rechecks. Prior fixes and open investigations remain historical evidence until verified for the current incident.
- Persisted check leases/source snapshots protect concurrent work. Reads flag reopened or changed source tickets while retaining earlier fixes. Offline or invalid AI review produces explicitly unreviewed suggestions rather than a false completed review.
- Added `incident.catch_up` and `incident.related` MCP tools; ticket chat may use reviewed related summaries, with referenced IDs recorded in each exchange. Other incidents' raw chats and all private workspace history remain excluded.
- Verification: **226 Python tests passed, 3 environment-dependent PostgreSQL tests skipped; 41 frontend tests passed**. Changed-file Ruff/format checks, frontend syntax/formatting checks, and strict docs build/artifact checks passed. A disposable real-Ollama API check automatically matched an earlier resolved ticket as a possible regression and saved a 1,762-character shared catch-up with a related-ticket context reference, without changing incident status or timeline version.

## Conversation library (2026-10-08)

- Integrated a conversation library with the existing demo. Save current chat captures an immutable transcript snapshot; import accepts pasted text from outside AI tools.
- Summaries and category suggestions use the configured model, with labeled local excerpts/keyword categories on model failure. Long inputs disclose omitted middle content while preserving the complete transcript.
- Projects, categories, and tags are editable. Search covers authorized summaries and raw transcripts; filters support project, category, ownership, and sharing scope.
- Every archive starts private to its browser session. Sharing publishes summary and raw chat together, and revocation removes future read/search access. Archives do not enter assistant context automatically.
- Validation: **18 targeted backend tests and 8 frontend tests passed**, including cross-browser privacy, direct-ID spoofing, revocation, persistence, source snapshots, model-context isolation, and stored-markup safety.
- Remaining scope: company sign-in/project memberships, automatic external-tool capture, and broader empirical summary/retrieval quality evaluation. OpenCode integration is optional for this iteration.

## Shared ticket AI (2026-10-08)

- Added a shared AI conversation above each incident's timeline. Prompts and completed replies persist with author identity, timestamps, model name, and references to context supplied to the model.
- Teammates can follow pending exchanges and continue the same conversation. Model input includes only this incident's evidence and completed history; private chats, global shared notes, and other incidents are excluded.
- Added a streaming HTTP endpoint and `incident.chat` MCP tool. Replies use the existing configured provider with explicit failures, request-key replay, a cross-process pending lease, and disconnect recovery. AI chat never changes incident decisions or official timeline updates.
- Existing incident records remain compatible. The incident guide covers context limits, team visibility, errors, and backup of shared conversations.
- Verification: **186 Python tests passed, 3 environment-dependent PostgreSQL tests skipped; 31 frontend tests passed**. Changed-file Ruff/format checks, frontend syntax/Prettier checks, and strict documentation build/artifact checks passed. A disposable local Ollama smoke test saved a complete 1,276-character reply from `llama3.2:3b`, confirmed persistence after reopening the store, and preserved incident status and timeline version. Visual browser review remains unavailable in this session.

## Software incident mode (2026-10-08)

- Added a separate incident workspace at `/incidents`, linked from the chat workspace. Direct contributions from people and agents feed each incident's attributed timeline.
- Incident status, severity, owner, hypotheses, evidence, actions, root cause, and resolution belong to incident records. Human review changes require an expected version; agents cannot confirm status, reviews, or resolutions.
- Added four authenticated MCP tools: `incident.list`, `incident.get`, `incident.create`, and `incident.update`. Agent summaries cite existing incident updates; URLs are stored without fetching.
- The local team shares incidents under the existing browser-session and bearer-identity model. `data/incidents.json` uses its own file lock and atomic persistence and is outside the existing memory backup/export contract.
- See [Software incidents](incidents.md) for operation and integration.
- Verification: **136 Python tests passed, 3 environment-dependent PostgreSQL tests skipped; 20 frontend tests passed**. Changed Python files pass Ruff and formatting checks; changed frontend files pass Prettier and JavaScript syntax checks. Strict docs build and artifact checks passed. Repository-wide Ruff still reports pre-existing issues in the demo/prototype scripts. Browser visual review was unavailable because this session exposed no browser surface.

## Shared workspace rebuild (2026-09-26)

- Replaced the primary browser surface with two independent local chats surrounding the shared context graph. Generic participant names are editable; each chat has its own share control.
- The graph is built from backend data with participant, exchange, shared-context, and note nodes plus directed typed edges. Nodes can be selected to inspect their connections; the SVG uses a restrained palette, labeled relation types, and static arrows.
- Ollama is the default provider and `llama3.2:3b` is the default model. The server warms the model on startup, requests a bounded concise answer, keeps it loaded for 30 minutes after use, streams output into the chat, and creates share notes without an extra model call.
- Chat history and shared notes persist atomically in `data/shared_context.json`; the workspace reset removes that file and clears the in-memory state.
- Manual local Ollama streaming check: first text arrived in 352 ms and 1.37 s for consecutive requests (model already warm); complete replies took 3.8 s and 5.4 s. The shared exchange produced 6 graph nodes and 4 typed edges. The demo state was reset afterward.
- Python compilation, frontend JavaScript syntax, Ruff checks, and generated documentation completed. No full test suite was run for this rebuild.

## Shared graph readability pass

- Replaced the dark grid, glow, and moving dashed lines with a calm card-and-arrow graph. Chat, turn, shared-context, and note nodes have consistent shapes and readable text; relation colors are explained in a compact legend.
- The graph shows up to four turns per chat and four recent notes, prioritizing source turns so every visible note retains its provenance edge. The complete note list stays in a collapsed disclosure; selecting a node highlights only its connected edges, and selecting a note reveals its full text and source turn.
- Added a compact mobile graph layout so the full structure fits the narrow viewport without horizontal panning. Browser review covered desktop and mobile sizes without changing the existing saved chat data.
- The default frontend tests now target the shared workspace: graph nodes and typed edges, mobile layout switching, source-turn inclusion, safe note rendering, connection highlighting, keyboard selection, empty-state behavior, and a dense-graph cap. The previous memory-console interaction test still targets markup no longer used by the rebuilt app.
- A live graph snapshot check confirmed every edge endpoint resolves to an existing node and every contribution edge links a turn to a note.
- Validation after this pass: Python suite **58 passed, 3 skipped**; shared-workspace frontend suite **3 passed**; scoped Ruff/format checks and strict documentation build passed.

## Team workspace and graph repair

- Fixed the graph's numeric turn-ID incompatibility: the original frontend sorted numeric API IDs with a string-only method, which could also interrupt chat submission during rendering.
- Replaced the two hard-coded lanes with browser-owned chat tabs, Add chat, name entry, and a team invitation link. Names and browser ownership survive a server restart. Existing two-chat records remain stored during migration.
- The central graph includes all registered participants and each member's latest shared note; member focus shows up to six. Numeric IDs, source turns, and typed edges are rendered from actual API data. Selection follows note provenance; the graph viewport scrolls to keep text readable for larger teams.
- Active browsers synchronize every two seconds (five seconds while hidden). Drafts and streamed replies survive incoming team updates. Private history is returned only to the owning browser; untrusted participant headers and cross-browser participant overrides cannot select another chat.
- Eight independent browser sessions and concurrent shared contributions are covered by backend integration tests. The frontend regression fixtures are generated by the actual Python serializer, avoiding the old string-only mocks. Global reset now requires administrator authentication.
- Validation: full Python suite **63 passed, 3 skipped**; final team/console checks **12 passed**; frontend suite **3 passed**. Browser checks covered joining, sharing, adding a chat, live team updates, draft preservation, graph inspection, and an error-free console. Compact graph bounds are covered by frontend tests; the in-app browser did not apply its requested mobile viewport override.
- A disposable live Ollama request returned first text in **2.63 seconds** and completed in **3.9 seconds**. Team invitations use one server address reachable by all devices on the same network; private conversations are not copied into the public graph.

## Share-note switch and isolation (2026-09-26)

- Replaced the checkbox with an accessible On/Off switch, visible state and scope guidance, and private/shared exchange labels. Sending waits for the setting to save; the switch is locked while that chat replies. Failed saves leave the last confirmed setting visible.
- Each exchange uses the sharing setting captured when its reply begins. Shared requests exclude earlier private exchanges from model context; enabling sharing does not retrospectively publish private history, and disabling it does not retract already shared notes.
- Added backend coverage for Off/On/Off/On isolation, cross-browser visibility, per-chat settings, persistence, boolean validation, and mid-stream changes, plus frontend checks for switch semantics, pending saves, polling, send guards, and failure recovery.
- Browser verification confirmed **Off → On → Off** produced private/shared/private exchanges and exactly one shared note; the existing note remained after switching off. Final targeted checks: **15 backend tests** and **4 frontend tests** passed.

## Verified on 2026-09-18

- Backend: `uv run pytest -q` — **58 passed, 3 skipped**. The skips are environment-dependent PostgreSQL checks.
- Frontend: `npm test` — **9 passed**.
- Static checks: `uv run ruff check .`, `uv run ruff format --check .`, JavaScript syntax checks, and `uv build` — **passed**.
- Documentation: `uv run pytest -q tests/test_docs.py tests/test_buildout.py`, `uv run mkdocs build --strict`, and `uv run python scripts/check_docs.py` — **passed**.
- Evaluation: `uv run memora evaluate` — deterministic lexical fixture run passed with 100% authorized recall, 100% precision, and 0% observed leakage in the main run. Its privacy negative control detected the injected unauthorized event; this is a test result, not a security proof.

## Product contract slice

Added authenticated HTTP and official MCP operations for `memory.query`, `memory.propose`, `memory.diff`, `memory.commit`, and `memory.forget`. Queries return a snapshot identity, freshness, authorized citations, and unresolved conflicts. Proposals remain attributed until an owner commits a selected perspective with an expected version. Diffs are permission-filtered across recorded revisions. Forgetting clears managed payloads, history, and conflicts while retaining a minimal tombstone; it does not claim to erase already delivered client data or operator backups.

The release graph now adds persisted branches, typed claim operations, proposal records, append-only commits with parent edges, conservative three-way merges, explicit merge-conflict records, and compensating reverts. Branch heads are checked atomically under the existing JSON/PostgreSQL transaction lock.

Reviewed branch snapshots can be published through `memory.publish` by a workspace owner. Publication creates a new shared event and intentionally keeps branch lineage and private evidence out of the shared payload.

## Working surface

The runnable surface is documented in [Quick start](getting-started.md), [Development](development.md), and [Architecture](architecture.md): JSON or PostgreSQL memory persistence, authenticated FastAPI routes, official MCP stdio and Streamable HTTP transports with 32 tools, the browser workspace, incident mode with shared AI and integration console, two-agent demonstrations, reset/backup workflows, and the evaluation CLI. `BUILDOUT_PLAN.md` contains the detailed implementation record and deliberate limitations.

## Remaining limitations

This is a centralized local MVP, not a production deployment. It uses static local bearer credentials, trusted operator-side configuration/backups, a small JSONB PostgreSQL adapter, and deterministic/local retrieval by default. OAuth, public deployment hardening, full bitemporal semantics, external side-effect execution, and broad benchmark claims remain out of scope. No browser test runner beyond the existing jsdom interaction suite is installed in this checkout.
