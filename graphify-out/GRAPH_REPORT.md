# Graph Report - Memora  (2026-11-30)

## Corpus Check
- 140 files · ~131,135 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: .css 7, (none) 5, .jsonl 2)

## Summary
- 1898 nodes · 4492 edges · 120 communities (99 shown, 21 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 534 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a45f82ec`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryError
- Semantic Vector Search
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
- KtpWiki
- shared_workspace.test.cjs
- ._record_visible
- ktp_workspace.test.cjs
- package.json
- Neon storage
- MemoryError
- console.py
- ktp.js
- protocol.py
- Lakebase Postgres
- json
- Claimable Neon
- env
- Architecture
- Shared chats. Connected context.
- SlackNotes
- Implementation progress
- Access and identity
- Connecting agents
- Changelog
- Maintaining these docs
- Deploy the documentation separately
- Start the shared workspace
- Memory, conflicts, and time
- Testing and releases
- slack_bot.py
- deploy
- Retrieval and evaluation
- pull_request_template.md
- with
- test_ktp_wiki.py
- jobs
- test_incidents_domain.py
- incidents.js
- AGENTS.md
- slack-bot.md
- RUNNING.md
- vercel.json
- memora-mcp
- jobs
- incidents.py
- bot.py
- Operations runbook
- test_incident_insights.py
- mkdocs.yml
- steps
- links
- Operate and maintain
- palette
- theme
- nav
- Understand the code
- Start here
- markdown_extensions
- test_incident_assistant.py
- pytest
- package_docs.py
- Links
- incidents.test.cjs
- hybrid-search.md
- Full-Text Search with BM25 Ranking
- Setup Flow
- library.js
- incident_insights.py
- provider
- Troubleshooting and Neon-Specific Performance
- IncidentAssistant
- SharedContext
- Benchmarks
- Memora buildout plan
- marketplace.js
- conversation_library.test.cjs
- Live software incidents
- shared_context.py
- ktp_wiki.py
- create_server
- KTP wiki knowledge workspace
- Telegram bot for Memora
- Deploy the Memora application to Vercel
- test_conversation_library.py
- test_buildout.py
- .completion_stream
- on
- library-extras.js
- Neon Infrastructure as Code
- Conversation library
- concurrency
- Getting Started with Neon
- perspective

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 137 edges
2. `MemoryError` - 117 edges
3. `SharedContext` - 63 edges
4. `create_mcp()` - 63 edges
5. `MemoryService` - 61 edges
6. `IncidentStore` - 53 edges
7. `StrictModel` - 45 edges
8. `create_incident()` - 45 edges
9. `utcnow()` - 37 edges
10. `IncidentChatInput` - 35 edges

## Surprising Connections (you probably didn't know these)
- `Catch me up` --references--> `catch_up()`  [INFERRED]
  docs/incidents.md → tests/test_incident_insights.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py

## Import Cycles
- None detected.

## Communities (120 total, 21 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.08
Nodes (15): IdentityRegistry, User, utcnow(), MemoryService, mutate(), mutate(), mutate(), read() (+7 more)

### Community 1 - "Semantic Vector Search"
Cohesion: 0.22
Nodes (9): Build the Index, Contents, Create the Extension, Prepare Embeddings, Query, Semantic Vector Search, Tune Search, Tune the Index (+1 more)

### Community 2 - "StoreInput"
Cohesion: 0.16
Nodes (23): memory_propose(), AccessRules, PerspectiveInput, StoreInput, test_postgres_concurrency_and_idempotency(), shared(), test_archive_timestamps_read_only_and_restart(), test_claimed_identity_cannot_spoof_creator() (+15 more)

### Community 3 - "create_app"
Cohesion: 0.03
Nodes (12): create_app(), conversation_bookmark(), conversation_history(), conversation_history_restore(), conversation_move(), conversation_trash_change(), feature_result(), folder_overview() (+4 more)

### Community 4 - "test_shared_context.py"
Cohesion: 0.12
Nodes (11): create_vercel_app(), lifespan(), test_vercel_runtime_uses_durable_adapters(), team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies() (+3 more)

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 6 - "sys"
Cohesion: 0.15
Nodes (7): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory(), test_authenticated_remote_mcp_and_revocation()

### Community 7 - "Memora"
Cohesion: 0.13
Nodes (15): Access rules, Automatic Vercel deployments, Connect an MCP client, Developer interfaces, Evaluation and tests, Integration APIs, Internal documentation platform, KTP wiki workspace (+7 more)

### Community 8 - "Neon"
Cohesion: 0.11
Nodes (18): Architecture: How to Use Neon, Backend Primitives, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Gotchas, How checkout composes with neon.ts (+10 more)

### Community 9 - "api.py"
Cohesion: 0.13
Nodes (23): _Document, _Incident, IncidentCreate, AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput (+15 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "create_mcp"
Cohesion: 0.11
Nodes (38): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), get_incident_provider() (+30 more)

### Community 12 - "KtpWiki"
Cohesion: 0.08
Nodes (10): PostgresDocument, PostgresIdentities, PostgresSharedContext, PostgresWiki, Config, create_runtime_app(), test_auxiliary_document_serializes_replicas_and_rolls_back(), test_chat_and_sessions_survive_replica_restart() (+2 more)

### Community 13 - "shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 14 - "remote.py"
Cohesion: 0.14
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 15 - "test_incidents_api.py"
Cohesion: 0.10
Nodes (36): anyio_backend(), disable_background_wiki_network(), identities(), service(), add(), auth(), create(), human() (+28 more)

### Community 16 - "cli.py"
Cohesion: 0.16
Nodes (15): connection_urls(), inspect(), main(), migrate(), main(), evaluate(), export_backup(), import_backup() (+7 more)

### Community 17 - "shared-app.js"
Cohesion: 0.17
Nodes (23): accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames, inspectNode() (+15 more)

### Community 18 - "with"
Cohesion: 0.07
Nodes (27): runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, jobs, build (+19 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.17
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 20 - "KtpWiki"
Cohesion: 0.22
Nodes (4): digest(), KtpWiki, relevance(), terms()

### Community 21 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 23 - "ktp_workspace.test.cjs"
Cohesion: 0.17
Nodes (8): assert, copy(), fs, html, { JSDOM }, script, { test }, workspace()

### Community 24 - "package.json"
Cohesion: 0.14
Nodes (16): dependencies, @neon/config@^1.3.2, @neon/env@^1.2.3, devDependencies, jsdom@26.1.0, prettier@3.6.2, name, private (+8 more)

### Community 25 - "Neon storage"
Cohesion: 0.29
Nodes (5): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected

### Community 26 - "MemoryError"
Cohesion: 0.09
Nodes (26): conversation_collection_change(), conversation_collection_create(), conversation_library_edit(), conversation_library_read(), conversation_library_save(), conversation_note(), identity(), incident_actor() (+18 more)

### Community 28 - "ktp.js"
Cohesion: 0.38
Nodes (10): addMessage(), ask(), esc(), load(), mutate(), notice(), renderStatus(), renderSuggestions() (+2 more)

### Community 30 - "Lakebase Postgres"
Cohesion: 0.15
Nodes (13): Autoscaling, Branching, Connection Pooling, Gotchas, Instant Restore, IP Allow Lists, Lakebase Postgres, Lakebase Search (+5 more)

### Community 31 - "json"
Cohesion: 0.19
Nodes (4): backlog(), fence(), generate(), write()

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "env"
Cohesion: 0.15
Nodes (14): MEMORA_TEST_ADMIN_URL, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, postgres, env, image, options (+6 more)

### Community 34 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "SlackNotes"
Cohesion: 0.13
Nodes (22): LocalAnswerer, run(), generate_answers(), SlackNotes, source_link(), Publisher, event(), test_connector_attribution_does_not_match_unrelated_notes() (+14 more)

### Community 37 - "Implementation progress"
Cohesion: 0.10
Nodes (20): Catch-up and related tickets (2026-10-21), Conversation library (2026-10-08), Folder-first organization (2026-11-07), Folder overview, bookmarks, revisions, and trash (2026-11-04), Implementation progress, Investigation guidance and fix outcomes (2026-10-29), Product contract slice, Product marketplace (2026-11-18) (+12 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.12
Nodes (16): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Conversation library, 2026-10-08 — Live software incidents, 2026-10-08 — Shared ticket AI, 2026-10-21 — Catch-up and related incidents, 2026-10-22 — Shared conversation collections (+8 more)

### Community 41 - "Maintaining these docs"
Cohesion: 0.33
Nodes (6): Backlog states, Build safety, Changelog entry, Local refresh, Maintaining these docs, Sources of truth

### Community 42 - "Deploy the documentation separately"
Cohesion: 0.33
Nodes (6): Build the artifact, Container, Deploy the documentation separately, Ongoing updates, Other hosts, Protected standalone server

### Community 43 - "Start the shared workspace"
Cohesion: 0.29
Nodes (7): Developer interfaces, Existing configured workspace, Fresh checkout, Join from eight browsers or devices, Prepare semantic retrieval, Run the documentation platform, Start the shared workspace

### Community 44 - "Memory, conflicts, and time"
Cohesion: 0.33
Nodes (5): Event lifecycle, Memory, conflicts, and time, Perspective and arbitration, Sources and evidence, Time and revision history

### Community 45 - "Testing and releases"
Cohesion: 0.40
Nodes (4): Change workflow, Local checks, Release independence, Testing and releases

### Community 46 - "slack_bot.py"
Cohesion: 0.12
Nodes (5): main(), phase(), clean_text(), main(), terms()

### Community 47 - "deploy"
Cohesion: 0.15
Nodes (13): env, environment, if, name, needs, runs-on, timeout-minutes, VERCEL_ORG_ID (+5 more)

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
Cohesion: 0.06
Nodes (71): ChatTurn, _FixAttempt, FixAttemptChange, FixAttemptInput, HypothesisReview, IncidentChange, IncidentChatInput, IncidentStore (+63 more)

### Community 59 - "incidents.js"
Cohesion: 0.17
Nodes (40): acceptChatIncident(), activeChatPending(), activeRelatedPending(), askTicketAI(), attemptMode(), authorText(), badge(), captureAttemptDrafts() (+32 more)

### Community 64 - "vercel.json"
Cohesion: 0.22
Nodes (8): excludeFiles, maxDuration, framework, functions, app.py, git, deploymentEnabled, $schema

### Community 66 - "jobs"
Cohesion: 0.18
Nodes (10): runs-on, timeout-minutes, jobs, frontend, quality, name, permissions, contents (+2 more)

### Community 67 - "incidents.py"
Cohesion: 0.14
Nodes (6): score(), _Actor, _Author, test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 68 - "bot.py"
Cohesion: 0.11
Nodes (23): as_events(), chat_history(), chat_reply(), chat_tag(), handle(), llm(), load_env(), load_last_seen() (+15 more)

### Community 69 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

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

### Community 75 - "Operate and maintain"
Cohesion: 0.29
Nodes (7): Operate and maintain, Deploy the application to Vercel, Deploy the docs separately, Maintaining these docs, Neon storage, Runbook, Testing and releases

### Community 76 - "palette"
Cohesion: 0.29
Nodes (7): accent, primary, scheme, toggle, palette, icon, name

### Community 77 - "theme"
Cohesion: 0.29
Nodes (7): theme, favicon, features, font, language, logo, name

### Community 78 - "nav"
Cohesion: 0.33
Nodes (6): Connecting agents, Data schemas, HTTP API, MCP tools, nav, Integration reference

### Community 79 - "Understand the code"
Cohesion: 0.33
Nodes (6): Understand the code, Access and identity, Architecture, Code map, Memory, conflicts, and time, Retrieval and evaluation

### Community 80 - "Start here"
Cohesion: 0.33
Nodes (6): Start here, Build tally, Changelog, Engineering home, Quick start, Software incidents

### Community 81 - "markdown_extensions"
Cohesion: 0.67
Nodes (3): markdown_extensions, toc, permalink

### Community 82 - "test_incident_assistant.py"
Cohesion: 0.19
Nodes (21): auth(), chat(), chat_app(), create_incident(), events(), model_stub(), path(), responder() (+13 more)

### Community 83 - "pytest"
Cohesion: 0.06
Nodes (37): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), call(), console(), headers() (+29 more)

### Community 84 - "package_docs.py"
Cohesion: 0.29
Nodes (3): Choose CLI or MCP, check(), main()

### Community 86 - "incidents.test.cjs"
Cohesion: 0.10
Nodes (22): addEntry(), assert, chatRecord(), chatTurn(), copy(), current(), fixAttempt(), fixture (+14 more)

### Community 87 - "hybrid-search.md"
Cohesion: 0.38
Nodes (3): Adapt the Hybrid Search, Hybrid Search, RRF Example

### Community 88 - "Full-Text Search with BM25 Ranking"
Cohesion: 0.33
Nodes (6): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively

### Community 89 - "Setup Flow"
Cohesion: 0.33
Nodes (6): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Setup Flow, When to use pooled vs direct connections

### Community 90 - "library.js"
Cohesion: 0.19
Nodes (32): applyNoteColors(), bindOrganizationPicker(), escapeLibrary(), folderPath(), libraryApi(), libraryBookmarks, libraryCollections, libraryElement() (+24 more)

### Community 91 - "incident_insights.py"
Cohesion: 0.21
Nodes (8): _Assessment, IncidentInsights, previous_fix(), ranked_candidates(), terms(), _Review, words(), incident_create()

### Community 93 - "Troubleshooting and Neon-Specific Performance"
Cohesion: 0.40
Nodes (5): Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Troubleshooting and Neon-Specific Performance

### Community 94 - "IncidentAssistant"
Cohesion: 0.27
Nodes (5): clip(), fit_excerpt(), IncidentAssistant, include_related(), test_metadata_evidence_and_history_respect_one_context_budget()

### Community 96 - "Benchmarks"
Cohesion: 0.33
Nodes (3): incident_chat_stream(), events(), Benchmarks

### Community 97 - "Memora buildout plan"
Cohesion: 0.15
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 98 - "marketplace.js"
Cohesion: 0.17
Nodes (11): addText(), count, detail, dialog, emptyState, filters, launchLink, productCards (+3 more)

### Community 99 - "conversation_library.test.cjs"
Cohesion: 0.15
Nodes (8): assert, extras, fs, html, { JSDOM }, record, script, { test }

### Community 100 - "Live software incidents"
Cohesion: 0.14
Nodes (14): Loki-compatible read API, Observability, Catch me up, Direct agent updates, Investigate with the shared ticket AI, Live software incidents, Manage status and resolution, Record evidence and coordinate work (+6 more)

### Community 103 - "ktp_wiki.py"
Cohesion: 0.20
Nodes (3): main(), request(), atomic_json()

### Community 104 - "create_server"
Cohesion: 0.38
Nodes (5): create_server(), authenticated(), end_headers(), __init__(), send_head()

### Community 106 - "KTP wiki knowledge workspace"
Cohesion: 0.33
Nodes (6): KTP wiki knowledge workspace, Optional source and sidebar integration, Review and publication, Run locally, Sharing and suggestions, Storage and scope

### Community 107 - "Telegram bot for Memora"
Cohesion: 0.33
Nodes (5): Limits, Options (`.env`), Setup, Telegram bot for Memora, What it does

### Community 108 - "Deploy the Memora application to Vercel"
Cohesion: 0.40
Nodes (4): Deploy the Memora application to Vercel, One-time setup, Runtime configuration, Serverless operation

### Community 110 - "test_conversation_library.py"
Cohesion: 0.22
Nodes (8): test_bulk_moves_are_atomic_private_and_support_unfiled_home(), test_import_validation_snapshot_persistence_and_metadata(), test_nested_folders_rename_move_privacy_and_cycle_prevention(), test_organization_choices_are_permission_filtered_canonical_and_search_independent(), test_private_archives_search_sharing_and_revocation(), test_shared_collection_contributions_privacy_revocation_and_persistence(), test_standalone_notes_are_private_editable_searchable_and_never_summarized(), test_user_notes_attribution_editing_search_privacy_and_persistence()

### Community 111 - "test_buildout.py"
Cohesion: 0.24
Nodes (10): shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl(), test_idempotency_is_atomic_scoped_and_rejects_changed_payload(), test_product_contract_query_diff_commit_and_forget(), test_release_graph_isolated_branches_conservative_merge_and_revert(), test_rotated_console_token_rebinds_cached_sdk_server() (+2 more)

### Community 112 - ".completion_stream"
Cohesion: 0.22
Nodes (6): test_broken_local_streams_fail_instead_of_completing_a_partial_reply(), test_compatible_provider_limits_reply_and_has_no_chat_side_effects(), test_local_stream_uses_supplied_ticket_messages_without_workspace_memory(), response(), test_structured_review_sends_native_schema_and_uses_deterministic_temperature(), test_unconfigured_model_cannot_produce_a_demo_reply()

### Community 113 - "on"
Cohesion: 0.40
Nodes (5): on, pull_request, push, workflow_dispatch, branches

### Community 114 - "library-extras.js"
Cohesion: 0.57
Nodes (7): api(), dialog(), renderOverview(), showBookmarks(), showHistory(), showTrash(), trashItem()

### Community 115 - "Neon Infrastructure as Code"
Cohesion: 0.29
Nodes (7): Branch configuration, Function env and `neon deploy`, Neon Infrastructure as Code, Provision services with neon config, Type-safe config: invalid setups don't compile, Type-safe env vars with parseEnv, preview()

### Community 116 - "Conversation library"
Cohesion: 0.40
Nodes (5): Browsing and moving items, Conversation library, Folder overview, bookmarks, history, and trash, Standalone notes and project folders, User notes and organization choices

### Community 117 - "concurrency"
Cohesion: 0.67
Nodes (4): concurrency, cancel-in-progress, group, concurrency

### Community 119 - "Getting Started with Neon"
Cohesion: 0.50
Nodes (4): Getting Started with Neon, Getting Started with the Neon CLI, Getting Started with the Neon MCP Server, Useful CLI Commands

### Community 120 - "perspective"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

## Knowledge Gaps
- **1 isolated node(s):** `memora-mcp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 666 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `StoreInput`, `test_shared_context.py`, `api.py`, `KtpWiki`, `remote.py`, `test_incidents_api.py`, `cli.py`, `KtpWiki`, `MemoryError`, `console.py`, `json`, `test_ktp_wiki.py`, `test_incidents_domain.py`, `test_incident_insights.py`, `test_incident_assistant.py`, `pytest`, `incident_insights.py`, `provider`, `IncidentAssistant`, `SharedContext`, `Benchmarks`, `test_conversation_library.py`, `test_buildout.py`, `perspective`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `test_api_admin_review_and_embed_policy()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `memora-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.08058608058608059 - nodes in this community are weakly interconnected._
- **Why does `Memora` connect `Memora` to `perspective`, `progress.md`, `frontend.test.cjs`, `Conversation library`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `RegistryVerifier`) actually correct?**
  _`MemoryError` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Should `create_app` be split into smaller, more focused modules?**
  _Cohesion score 0.03146997929606625 - nodes in this community are weakly interconnected._