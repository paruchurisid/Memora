# Graph Report - Memora  (2026-12-07)

## Corpus Check
- 143 files · ~133,528 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: .css 7, (none) 5, .jsonl 2)

## Summary
- 1928 nodes · 4535 edges · 109 communities (92 shown, 17 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 536 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bd6c4bcf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryService
- incident_actor
- StoreInput
- create_app
- test_shared_context.py
- scripts/shared-context-prototype/server.py
- sys
- Memora
- Neon
- api.py
- app.js
- create_mcp
- KtpWiki
- shared-context-prototype/server.py
- remote.py
- test_incidents_api.py
- cli.py
- shared-app.js
- with
- frontend.test.cjs
- fastapi_testclient
- shared_workspace.test.cjs
- test_console.py
- ktp_workspace.test.cjs
- package.json
- Operations runbook
- MemoryError
- ConsoleBridge
- ktp.js
- protocol.py
- Lakebase Postgres
- json
- Claimable Neon
- env
- Architecture
- ._operate
- SlackNotes
- Implementation progress
- index.md
- Connecting agents
- Changelog
- Maintaining these docs
- IdentityRegistry
- Start the shared workspace
- Memory, conflicts, and time
- progress.md
- incident_insights.py
- deploy
- json
- Retrieval and evaluation
- pull_request_template.md
- with
- test_ktp_wiki.py
- jobs
- test_incidents_domain.py
- incidents.js
- AGENTS.md
- Memora product and workflows
- RUNNING.md
- vercel.json
- memora-mcp
- jobs
- auth.py
- bot.py
- KtpWiki
- test_incident_insights.py
- mkdocs.yml
- steps
- links
- Live software incidents
- palette
- theme
- nav
- Develop
- markdown_extensions
- test_incident_assistant.py
- pytest
- Neon Infrastructure as Code
- test_docs.py
- incidents.test.cjs
- ._filter_references
- Neon storage
- Access and identity
- library.js
- incident_insights.py
- Integrate
- Benchmarks
- IncidentAssistant
- SharedContext
- SemanticSearch
- Memora buildout plan
- marketplace.js
- conversation_library.test.cjs
- Getting Started with Neon
- load_env
- setup_local_postgres.py
- KTP wiki knowledge workspace
- Telegram bot for Memora
- on
- library-extras.js
- concurrency

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 139 edges
2. `MemoryError` - 117 edges
3. `SharedContext` - 63 edges
4. `create_mcp()` - 63 edges
5. `MemoryService` - 62 edges
6. `IncidentStore` - 53 edges
7. `StrictModel` - 45 edges
8. `create_incident()` - 45 edges
9. `utcnow()` - 37 edges
10. `IncidentChatInput` - 35 edges

## Surprising Connections (you probably didn't know these)
- `From a browser action to storage` --references--> `MemoryService`  [INFERRED]
  docs/workspace.md → src/memora/service.py
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Catch me up` --references--> `catch_up()`  [INFERRED]
  docs/incidents.md → tests/test_incident_insights.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `test_evaluation_runs_are_persisted_and_scoped()` --uses--> `Benchmarks`  [INFERRED]
  tests/test_buildout.py → src/memora/benchmarks.py

## Import Cycles
- None detected.

## Communities (109 total, 17 thin omitted)

### Community 0 - "MemoryService"
Cohesion: 0.23
Nodes (4): utcnow(), MemoryService, redact(), new_id()

### Community 1 - "incident_actor"
Cohesion: 0.25
Nodes (11): get_incident_provider(), incident_actor(), incident_attempt(), incident_catch_up(), incident_chat(), incident_compare_fix(), incident_get(), incident_list() (+3 more)

### Community 2 - "StoreInput"
Cohesion: 0.07
Nodes (32): memory_propose(), AccessRules, PerspectiveInput, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl() (+24 more)

### Community 3 - "create_app"
Cohesion: 0.03
Nodes (14): HTTP example (PowerShell), create_app(), conversation_bookmark(), conversation_history(), conversation_history_restore(), conversation_move(), conversation_trash_change(), feature_result() (+6 more)

### Community 4 - "test_shared_context.py"
Cohesion: 0.18
Nodes (7): team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_stream_returns_only_owners_history_and_shared_graph()

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 6 - "sys"
Cohesion: 0.12
Nodes (9): data(), demo(), data(), demo(), parse_ids(), require(), structured(), test_two_real_mcp_agents_share_persisted_memory() (+1 more)

### Community 7 - "Memora"
Cohesion: 0.10
Nodes (20): Access rules, Automatic Vercel deployments, Browsing and moving items, Codebase wiki, Connect an MCP client, Conversation library, Developer interfaces, Evaluation and tests (+12 more)

### Community 8 - "Neon"
Cohesion: 0.11
Nodes (18): Architecture: How to Use Neon, Backend Primitives, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Gotchas, How checkout composes with neon.ts (+10 more)

### Community 9 - "api.py"
Cohesion: 0.07
Nodes (37): ToolCall, _Actor, _Author, ChatTurn, _Document, _FixAttempt, FixAttemptChange, FixAttemptInput (+29 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "create_mcp"
Cohesion: 0.15
Nodes (24): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+16 more)

### Community 12 - "KtpWiki"
Cohesion: 0.08
Nodes (10): PostgresDocument, PostgresIdentities, PostgresWiki, create_runtime_app(), create_vercel_app(), lifespan(), test_auxiliary_document_serializes_replicas_and_rolls_back(), test_identity_rotation_and_wiki_capture_survive_restart() (+2 more)

### Community 13 - "shared-context-prototype/server.py"
Cohesion: 0.08
Nodes (14): create_server(), authenticated(), end_headers(), __init__(), send_head(), do_chat(), format_shared(), fresh_state() (+6 more)

### Community 14 - "remote.py"
Cohesion: 0.14
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 15 - "test_incidents_api.py"
Cohesion: 0.10
Nodes (36): anyio_backend(), disable_background_wiki_network(), identities(), service(), add(), auth(), create(), human() (+28 more)

### Community 16 - "cli.py"
Cohesion: 0.14
Nodes (15): connection_urls(), inspect(), main(), migrate(), main(), export_backup(), import_backup(), PostgresStorage (+7 more)

### Community 17 - "shared-app.js"
Cohesion: 0.17
Nodes (23): accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames, inspectNode() (+15 more)

### Community 18 - "with"
Cohesion: 0.07
Nodes (27): runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, jobs, build (+19 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.17
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 20 - "fastapi_testclient"
Cohesion: 0.18
Nodes (6): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), test_wrapper_serves_existing_app_and_assets()

### Community 21 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 22 - "test_console.py"
Cohesion: 0.29
Nodes (8): call(), console(), headers(), test_bridge_cannot_spoof_user_or_promote_viewer(), test_conflict_roundtrip_uses_same_memory_as_rest(), test_errors_are_visible_mcp_envelopes(), test_identity_does_not_disclose_token_or_other_users(), test_sdk_discovery_and_response_envelope()

### Community 23 - "ktp_workspace.test.cjs"
Cohesion: 0.17
Nodes (8): assert, copy(), fs, html, { JSDOM }, script, { test }, workspace()

### Community 24 - "package.json"
Cohesion: 0.14
Nodes (16): dependencies, @neon/config@^1.3.2, @neon/env@^1.2.3, devDependencies, jsdom@26.1.0, prettier@3.6.2, name, private (+8 more)

### Community 25 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 26 - "MemoryError"
Cohesion: 0.10
Nodes (26): conversation_collection_change(), conversation_collection_create(), conversation_library_edit(), conversation_library_read(), conversation_library_save(), conversation_note(), identity(), incident_actor() (+18 more)

### Community 28 - "ktp.js"
Cohesion: 0.38
Nodes (10): addMessage(), ask(), esc(), load(), mutate(), notice(), renderStatus(), renderSuggestions() (+2 more)

### Community 30 - "Lakebase Postgres"
Cohesion: 0.04
Nodes (43): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+35 more)

### Community 31 - "json"
Cohesion: 0.18
Nodes (5): main(), backlog(), fence(), generate(), write()

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "env"
Cohesion: 0.15
Nodes (14): MEMORA_TEST_ADMIN_URL, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, postgres, env, image, options (+6 more)

### Community 34 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 35 - "._operate"
Cohesion: 0.20
Nodes (7): mutate(), mutate(), mutate(), mutate(), mutate(), mutate(), mutate()

### Community 36 - "SlackNotes"
Cohesion: 0.08
Nodes (25): main(), phase(), LocalAnswerer, main(), run(), generate_answers(), SlackNotes, source_link() (+17 more)

### Community 37 - "Implementation progress"
Cohesion: 0.10
Nodes (20): Catch-up and related tickets (2026-10-21), Conversation library (2026-10-08), Folder-first organization (2026-11-07), Folder overview, bookmarks, revisions, and trash (2026-11-04), Implementation progress, Investigation guidance and fix outcomes (2026-10-29), Product contract slice, Product marketplace (2026-11-18) (+12 more)

### Community 38 - "index.md"
Cohesion: 0.16
Nodes (8): Browse by topic, Get started, Implementation reference, Memora documentation, Slack shared-note worker, From a browser action to storage, Where changes belong, Workspace and marketplace

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.12
Nodes (16): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Conversation library, 2026-10-08 — Live software incidents, 2026-10-08 — Shared ticket AI, 2026-10-21 — Catch-up and related incidents, 2026-10-22 — Shared conversation collections (+8 more)

### Community 41 - "Maintaining these docs"
Cohesion: 0.13
Nodes (12): Backlog states, Build safety, Changelog entry, Local refresh, Maintaining these docs, Sources of truth, Build the artifact, Container (+4 more)

### Community 43 - "Start the shared workspace"
Cohesion: 0.22
Nodes (9): Developer interfaces, Existing configured workspace, Join from eight browsers or devices, Prepare semantic retrieval, Prerequisites, Run the documentation platform, Share a conversation, Start Memora (+1 more)

### Community 44 - "Memory, conflicts, and time"
Cohesion: 0.33
Nodes (5): Event lifecycle, Memory, conflicts, and time, Perspective and arbitration, Sources and evidence, Time and revision history

### Community 45 - "progress.md"
Cohesion: 0.15
Nodes (8): Change workflow, Local checks, Release independence, Testing and releases, Deploy the Memora application to Vercel, One-time setup, Runtime configuration, Serverless operation

### Community 46 - "incident_insights.py"
Cohesion: 0.27
Nodes (7): _Assessment, ranked_candidates(), terms(), _Review, words(), clean_text(), terms()

### Community 47 - "deploy"
Cohesion: 0.15
Nodes (13): env, environment, if, name, needs, runs-on, timeout-minutes, VERCEL_ORG_ID (+5 more)

### Community 51 - "json"
Cohesion: 0.20
Nodes (13): main(), request(), Provider, test_metadata_evidence_and_history_respect_one_context_budget(), test_omitted_related_snapshots_are_not_recorded_as_supplied_context(), folder(), save(), test_bookmarks_are_personal_persistent_and_access_filtered() (+5 more)

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 54 - "with"
Cohesion: 0.29
Nodes (7): with, cache, cache-dependency-glob, enable-cache, node-version, persist-credentials, python-version

### Community 55 - "test_ktp_wiki.py"
Cohesion: 0.13
Nodes (16): contribute(), install_index(), seed(), test_api_admin_review_and_embed_policy(), test_assistant_retrieves_only_deployed_content_and_uses_no_chat_history(), test_capture_failure_does_not_fail_chat_and_can_retry(), test_capture_only_shared_ktp_user_material_and_survives_restart(), test_deduplicates_across_conversations_and_concurrent_reconciliation() (+8 more)

### Community 56 - "jobs"
Cohesion: 0.25
Nodes (8): test, os, python, fail-fast, matrix, runs-on, strategy, timeout-minutes

### Community 57 - "test_incidents_domain.py"
Cohesion: 0.09
Nodes (62): HypothesisReview, IncidentChange, IncidentChatInput, IncidentStore, IncidentUpdate, test_attempt_excerpts_leave_room_for_current_evidence_without_duplicate_sources(), workspace(), assert_error() (+54 more)

### Community 59 - "incidents.js"
Cohesion: 0.17
Nodes (40): acceptChatIncident(), activeChatPending(), activeRelatedPending(), askTicketAI(), attemptMode(), authorText(), badge(), captureAttemptDrafts() (+32 more)

### Community 61 - "Memora product and workflows"
Cohesion: 0.11
Nodes (17): Ask or share in Slack, Browser workspace and memory API, Chat and share notes, Coordinate an incident, File, share, and recover library items, Find memory records as an authenticated caller, Get updates or chat on Telegram, Incidents and published knowledge (+9 more)

### Community 64 - "vercel.json"
Cohesion: 0.22
Nodes (8): excludeFiles, maxDuration, framework, functions, app.py, git, deploymentEnabled, $schema

### Community 66 - "jobs"
Cohesion: 0.18
Nodes (10): runs-on, timeout-minutes, jobs, frontend, quality, name, permissions, contents (+2 more)

### Community 67 - "auth.py"
Cohesion: 0.12
Nodes (8): archive(), evaluate(), score(), atomic_json(), Config, test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 68 - "bot.py"
Cohesion: 0.15
Nodes (20): as_events(), chat_history(), chat_reply(), chat_tag(), handle(), llm(), load_last_seen(), main() (+12 more)

### Community 69 - "KtpWiki"
Cohesion: 0.26
Nodes (4): digest(), KtpWiki, relevance(), terms()

### Community 70 - "test_incident_insights.py"
Cohesion: 0.19
Nodes (31): add(), auth(), catch_up(), configure(), create(), current(), historical_fix(), insights_app() (+23 more)

### Community 71 - "mkdocs.yml"
Cohesion: 0.14
Nodes (13): docs_dir, exclude_docs, extra, extra_css, generator, hooks, plugins, site_description (+5 more)

### Community 72 - "steps"
Cohesion: 0.21
Nodes (13): steps, DEPLOYMENT_URL, VERCEL_AUTOMATION_BYPASS_SECRET, steps, steps, env, id, if (+5 more)

### Community 73 - "links"
Cohesion: 0.29
Nodes (7): anchors, not_found, unrecognized_links, omitted_files, validation, links, nav

### Community 75 - "Live software incidents"
Cohesion: 0.14
Nodes (14): Loki-compatible read API, Observability, Catch me up, Direct agent updates, Investigate with the shared ticket AI, Live software incidents, Manage status and resolution, Record evidence and coordinate work (+6 more)

### Community 76 - "palette"
Cohesion: 0.29
Nodes (7): accent, primary, scheme, toggle, palette, icon, name

### Community 77 - "theme"
Cohesion: 0.29
Nodes (7): theme, favicon, features, font, language, logo, name

### Community 78 - "nav"
Cohesion: 0.18
Nodes (11): Configure Neon storage, Deploy Memora to Vercel, Deploy the documentation, Operate and troubleshoot, nav, Administer, Home, Use Memora (+3 more)

### Community 79 - "Develop"
Cohesion: 0.20
Nodes (10): Access and identity, Architecture, Build tally, Changelog, Code map, Maintain the documentation, Memory, conflicts, and time, Retrieval and evaluation (+2 more)

### Community 81 - "markdown_extensions"
Cohesion: 0.67
Nodes (3): markdown_extensions, toc, permalink

### Community 82 - "test_incident_assistant.py"
Cohesion: 0.19
Nodes (21): auth(), chat(), chat_app(), create_incident(), events(), model_stub(), path(), responder() (+13 more)

### Community 83 - "pytest"
Cohesion: 0.22
Nodes (11): create(), fixed(), Provider, relate(), test_attempt_context_records_latest_result_and_omission_count(), test_compare_uses_selected_third_match_and_only_its_saved_summary(), test_comparison_rejects_unreviewed_or_unlinked_target_without_saving_chat(), test_comparison_reports_reopened_source_and_changed_current_evidence() (+3 more)

### Community 84 - "Neon Infrastructure as Code"
Cohesion: 0.29
Nodes (7): Branch configuration, Function env and `neon deploy`, Neon Infrastructure as Code, Provision services with neon config, Type-safe config: invalid setups don't compile, Type-safe env vars with parseEnv, preview()

### Community 85 - "test_docs.py"
Cohesion: 0.53
Nodes (4): load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 86 - "incidents.test.cjs"
Cohesion: 0.10
Nodes (22): addEntry(), assert, chatRecord(), chatTurn(), copy(), current(), fixAttempt(), fixture (+14 more)

### Community 88 - "Neon storage"
Cohesion: 0.33
Nodes (5): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected

### Community 89 - "Access and identity"
Cohesion: 0.33
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 90 - "library.js"
Cohesion: 0.19
Nodes (32): applyNoteColors(), bindOrganizationPicker(), escapeLibrary(), folderPath(), libraryApi(), libraryBookmarks, libraryCollections, libraryElement() (+24 more)

### Community 91 - "incident_insights.py"
Cohesion: 0.40
Nodes (3): IncidentInsights, previous_fix(), incident_create()

### Community 92 - "Integrate"
Cohesion: 0.33
Nodes (6): Connect an agent, Data schemas, HTTP API, MCP tools, Run the Slack worker, Integrate

### Community 93 - "Benchmarks"
Cohesion: 0.33
Nodes (3): incident_chat_stream(), events(), Benchmarks

### Community 94 - "IncidentAssistant"
Cohesion: 0.33
Nodes (4): clip(), fit_excerpt(), IncidentAssistant, include_related()

### Community 95 - "SharedContext"
Cohesion: 0.05
Nodes (22): storage_info(), PostgresSharedContext, text_field(), LibraryFeatures, SharedContext, test_chat_and_sessions_survive_replica_restart(), test_ai_summary_uses_only_archive_and_falls_back(), test_bulk_moves_are_atomic_private_and_support_unfiled_home() (+14 more)

### Community 97 - "Memora buildout plan"
Cohesion: 0.15
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 98 - "marketplace.js"
Cohesion: 0.17
Nodes (11): addText(), count, detail, dialog, emptyState, filters, launchLink, productCards (+3 more)

### Community 99 - "conversation_library.test.cjs"
Cohesion: 0.15
Nodes (8): assert, extras, fs, html, { JSDOM }, record, script, { test }

### Community 100 - "Getting Started with Neon"
Cohesion: 0.50
Nodes (4): Getting Started with Neon, Getting Started with the Neon CLI, Getting Started with the Neon MCP Server, Useful CLI Commands

### Community 102 - "setup_local_postgres.py"
Cohesion: 0.10
Nodes (4): check(), Links, main(), PlainText

### Community 106 - "KTP wiki knowledge workspace"
Cohesion: 0.29
Nodes (6): KTP wiki knowledge workspace, Optional source and sidebar integration, Review and publication, Run locally, Sharing and suggestions, Storage and scope

### Community 107 - "Telegram bot for Memora"
Cohesion: 0.33
Nodes (5): Limits, Options (`.env`), Setup, Telegram bot for Memora, What it does

### Community 113 - "on"
Cohesion: 0.40
Nodes (5): on, pull_request, push, workflow_dispatch, branches

### Community 114 - "library-extras.js"
Cohesion: 0.57
Nodes (7): api(), dialog(), renderOverview(), showBookmarks(), showHistory(), showTrash(), trashItem()

### Community 117 - "concurrency"
Cohesion: 0.67
Nodes (4): concurrency, cancel-in-progress, group, concurrency

## Knowledge Gaps
- **1 isolated node(s):** `memora-mcp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 685 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `StoreInput`, `test_shared_context.py`, `api.py`, `KtpWiki`, `remote.py`, `test_incidents_api.py`, `cli.py`, `fastapi_testclient`, `test_console.py`, `MemoryError`, `ConsoleBridge`, `json`, `test_ktp_wiki.py`, `test_incidents_domain.py`, `KtpWiki`, `test_incident_insights.py`, `incident_assistant.py`, `test_incident_assistant.py`, `incident_insights.py`, `Benchmarks`, `IncidentAssistant`, `SharedContext`?**
  _High betweenness centrality (0.138) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `test_api_admin_review_and_embed_policy()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `memora-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `StoreInput` be split into smaller, more focused modules?**
  _Cohesion score 0.07207792207792207 - nodes in this community are weakly interconnected._
- **Why does `MemoryService` connect `MemoryService` to `SemanticSearch`, `StoreInput`, `auth.py`, `._operate`, `index.md`, `IdentityRegistry`, `KtpWiki`, `test_incidents_api.py`, `cli.py`, `incident_assistant.py`, `._filter_references`, `MemoryError`, `json`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `RegistryVerifier`) actually correct?**
  _`MemoryError` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Should `create_app` be split into smaller, more focused modules?**
  _Cohesion score 0.029988893002591634 - nodes in this community are weakly interconnected._