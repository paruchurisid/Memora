# Graph Report - Memora  (2026-11-04)

## Corpus Check
- 104 files · ~75,626 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 3, .css 3, .jsonl 2)

## Summary
- 1167 nodes · 2536 edges · 83 communities (70 shown, 13 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 302 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1ea8c5c2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryService
- Lakebase Postgres
- pytest
- create_app
- SharedContext
- scripts/shared-context-prototype/server.py
- team_app
- Memora buildout plan
- Neon
- .retrieve
- app.js
- Semantic Vector Search
- api.py
- cli.py
- create_mcp
- test_console.py
- Implementation progress
- shared-app.js
- env
- frontend.test.cjs
- IdentityRegistry
- buildout_demo.py
- Architecture
- pathlib
- package.json
- deploy/server.py
- owned_participant
- shared_workspace.test.cjs
- library.js
- conversation_library.test.cjs
- shared_context.py
- ._operate
- Claimable Neon
- service.py
- remote.py
- Shared chats. Connected context.
- Operations runbook
- with
- Access and identity
- Connecting agents
- Changelog
- Maintaining these docs
- Deploy the documentation separately
- Start the shared workspace
- Memory, conflicts, and time
- json
- postgres
- documentation
- mkdocs.yml
- MemoryError
- test_library_features.py
- Retrieval and evaluation
- pull_request_template.md
- check_docs.py
- hybrid-search.md
- console.py
- links
- palette
- HTTP example (PowerShell)
- AGENTS.md
- theme
- RUNNING.md
- Full-Text Search with BM25 Ranking
- memora-mcp
- Setup Flow
- Troubleshooting and Neon-Specific Performance
- nav
- Operate and maintain
- Understand the code
- Start here
- protocol.py
- markdown_extensions
- Handler
- library-extras.js
- test_api.py
- test_docs.py
- feature_result
- setup_local_postgres.py

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 98 edges
2. `MemoryError` - 80 edges
3. `MemoryService` - 67 edges
4. `SharedContext` - 47 edges
5. `create_mcp()` - 46 edges
6. `StoreInput` - 33 edges
7. `IdentityRegistry` - 30 edges
8. `PerspectiveInput` - 27 edges
9. `utcnow()` - 27 edges
10. `StrictModel` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py
- `Perspectives and time` --references--> `memory()`  [INFERRED]
  README.md → tests/frontend.test.cjs

## Import Cycles
- None detected.

## Communities (83 total, 13 thin omitted)

### Community 0 - "MemoryService"
Cohesion: 0.29
Nodes (5): utcnow(), MemoryService, redact(), new_id(), test_release_graph_isolated_branches_conservative_merge_and_revert()

### Community 1 - "Lakebase Postgres"
Cohesion: 0.15
Nodes (13): Autoscaling, Branching, Connection Pooling, Gotchas, Instant Restore, IP Allow Lists, Lakebase Postgres, Lakebase Search (+5 more)

### Community 2 - "pytest"
Cohesion: 0.18
Nodes (10): read(), shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_agent_management_persists_and_revokes_existing_identity(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl(), test_idempotency_is_atomic_scoped_and_rejects_changed_payload(), test_product_contract_query_diff_commit_and_forget() (+2 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (6): create_app(), memory_propose(), test_rotated_console_token_rebinds_cached_sdk_server(), test_organization_choices_are_permission_filtered_canonical_and_search_independent(), test_private_archives_search_sharing_and_revocation(), test_added_chats_and_sessions_survive_restart()

### Community 4 - "SharedContext"
Cohesion: 0.06
Nodes (16): archive(), text_field(), LibraryFeatures, SharedContext, test_ai_summary_uses_only_archive_and_falls_back(), test_import_validation_snapshot_persistence_and_metadata(), test_nested_folders_rename_move_privacy_and_cycle_prevention(), test_shared_collection_contributions_privacy_revocation_and_persistence() (+8 more)

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 7 - "Memora buildout plan"
Cohesion: 0.07
Nodes (28): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+20 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - ".retrieve"
Cohesion: 0.20
Nodes (24): evaluate(), AccessRules, PerspectiveInput, StoreInput, test_postgres_concurrency_and_idempotency(), shared(), test_archive_timestamps_read_only_and_restart(), test_claimed_identity_cannot_spoof_creator() (+16 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (37): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+29 more)

### Community 11 - "Semantic Vector Search"
Cohesion: 0.22
Nodes (9): Build the Index, Contents, Create the Extension, Prepare Embeddings, Query, Semantic Vector Search, Tune Search, Tune the Index (+1 more)

### Community 12 - "api.py"
Cohesion: 0.16
Nodes (22): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, ClaimOperation, CommitGraphInput, LifecycleInput (+14 more)

### Community 13 - "cli.py"
Cohesion: 0.18
Nodes (11): migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), JsonStorage, StorageError (+3 more)

### Community 14 - "create_mcp"
Cohesion: 0.15
Nodes (24): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+16 more)

### Community 15 - "test_console.py"
Cohesion: 0.29
Nodes (8): call(), console(), headers(), test_bridge_cannot_spoof_user_or_promote_viewer(), test_conflict_roundtrip_uses_same_memory_as_rest(), test_errors_are_visible_mcp_envelopes(), test_identity_does_not_disclose_token_or_other_users(), test_sdk_discovery_and_response_envelope()

### Community 16 - "Implementation progress"
Cohesion: 0.14
Nodes (14): Conversation library (2026-10-08), Folder overview, bookmarks, revisions, and trash (2026-11-04), Implementation progress, Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared conversation collections (2026-10-22), Shared graph readability pass (+6 more)

### Community 17 - "shared-app.js"
Cohesion: 0.16
Nodes (25): Provision services with neon config, accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames (+17 more)

### Community 18 - "env"
Cohesion: 0.07
Nodes (32): MEMORA_TEST_ADMIN_URL, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, runs-on, steps, jobs, frontend (+24 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.15
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 20 - "IdentityRegistry"
Cohesion: 0.19
Nodes (3): IdentityRegistry, User, read()

### Community 21 - "buildout_demo.py"
Cohesion: 0.18
Nodes (6): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory()

### Community 22 - "Architecture"
Cohesion: 0.15
Nodes (10): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries, Change workflow, Local checks (+2 more)

### Community 23 - "pathlib"
Cohesion: 0.17
Nodes (7): on_page_markdown(), on_pre_build(), backlog(), fence(), generate(), write(), test_authenticated_remote_mcp_and_revocation()

### Community 24 - "package.json"
Cohesion: 0.14
Nodes (16): dependencies, @neon/config@^1.3.2, @neon/env@^1.2.3, devDependencies, jsdom@26.1.0, prettier@3.6.2, name, private (+8 more)

### Community 25 - "deploy/server.py"
Cohesion: 0.14
Nodes (6): create_server(), authenticated(), end_headers(), __init__(), send_head(), main()

### Community 26 - "owned_participant"
Cohesion: 0.21
Nodes (12): conversation_library_save(), owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset() (+4 more)

### Community 27 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 28 - "library.js"
Cohesion: 0.24
Nodes (25): applyNoteColors(), bindOrganizationPicker(), escapeLibrary(), folderPath(), libraryApi(), libraryBookmarks, libraryCollections, libraryElement() (+17 more)

### Community 29 - "conversation_library.test.cjs"
Cohesion: 0.15
Nodes (8): assert, extras, fs, html, { JSDOM }, record, script, { test }

### Community 30 - "shared_context.py"
Cohesion: 0.18
Nodes (7): do_chat(), format_shared(), llm(), log_event(), run_inference(), run_summarizer(), snapshot()

### Community 31 - "._operate"
Cohesion: 0.20
Nodes (7): mutate(), mutate(), mutate(), mutate(), mutate(), mutate(), mutate()

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "service.py"
Cohesion: 0.18
Nodes (8): score(), Config, anyio_backend(), identities(), service(), test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 34 - "remote.py"
Cohesion: 0.14
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "Operations runbook"
Cohesion: 0.14
Nodes (12): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected, Back up, Common failures, Credential handling (+4 more)

### Community 37 - "with"
Cohesion: 0.10
Nodes (19): runs-on, steps, jobs, build, name, on, pull_request, push (+11 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.18
Nodes (10): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Conversation library, 2026-10-22 — Shared conversation collections, 2026-10-27 — User notes and reusable organization choices, 2026-11-04 — Folder overview, bookmarks, history, and trash, 2026-11-04 — Standalone notes and nested project folders (+2 more)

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

### Community 45 - "json"
Cohesion: 0.33
Nodes (5): main(), request(), connection_urls(), inspect(), main()

### Community 46 - "postgres"
Cohesion: 0.12
Nodes (16): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+8 more)

### Community 47 - "documentation"
Cohesion: 0.13
Nodes (14): context, dockerfile, file, build, cap_drop, ports, read_only, restart (+6 more)

### Community 48 - "mkdocs.yml"
Cohesion: 0.14
Nodes (13): docs_dir, exclude_docs, extra, extra_css, generator, hooks, plugins, site_description (+5 more)

### Community 49 - "MemoryError"
Cohesion: 0.12
Nodes (11): conversation_collection_change(), conversation_collection_create(), conversation_library_edit(), conversation_library_read(), conversation_note(), identity(), memory_graph_propose(), shared_context_member() (+3 more)

### Community 50 - "test_library_features.py"
Cohesion: 0.35
Nodes (9): folder(), save(), team(), test_bookmarks_are_personal_persistent_and_access_filtered(), test_comment_versions_and_trash_are_author_only(), test_folder_trash_preserves_sources_and_restores_nested_and_legacy_folders(), test_history_is_author_only_and_restore_keeps_current_permissions(), test_overview_deduplicates_descendants_and_filters_revoked_sources() (+1 more)

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 54 - "check_docs.py"
Cohesion: 0.18
Nodes (3): check(), Links, main()

### Community 55 - "hybrid-search.md"
Cohesion: 0.38
Nodes (3): Adapt the Hybrid Search, Hybrid Search, RRF Example

### Community 57 - "links"
Cohesion: 0.29
Nodes (7): anchors, not_found, unrecognized_links, omitted_files, validation, links, nav

### Community 58 - "palette"
Cohesion: 0.29
Nodes (7): accent, primary, scheme, toggle, palette, icon, name

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

### Community 61 - "theme"
Cohesion: 0.29
Nodes (7): theme, favicon, features, font, language, logo, name

### Community 64 - "Full-Text Search with BM25 Ranking"
Cohesion: 0.33
Nodes (6): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively

### Community 66 - "Setup Flow"
Cohesion: 0.33
Nodes (6): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Setup Flow, When to use pooled vs direct connections

### Community 67 - "Troubleshooting and Neon-Specific Performance"
Cohesion: 0.33
Nodes (6): Choose CLI or MCP, Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Troubleshooting and Neon-Specific Performance

### Community 68 - "nav"
Cohesion: 0.33
Nodes (6): Connecting agents, Data schemas, HTTP API, MCP tools, nav, Integration reference

### Community 69 - "Operate and maintain"
Cohesion: 0.33
Nodes (6): Operate and maintain, Deploy the docs separately, Maintaining these docs, Neon storage, Runbook, Testing and releases

### Community 70 - "Understand the code"
Cohesion: 0.33
Nodes (6): Understand the code, Access and identity, Architecture, Code map, Memory, conflicts, and time, Retrieval and evaluation

### Community 71 - "Start here"
Cohesion: 0.40
Nodes (5): Start here, Build tally, Changelog, Engineering home, Quick start

### Community 73 - "markdown_extensions"
Cohesion: 0.67
Nodes (3): markdown_extensions, toc, permalink

### Community 75 - "library-extras.js"
Cohesion: 0.57
Nodes (7): api(), dialog(), renderOverview(), showBookmarks(), showHistory(), showTrash(), trashItem()

### Community 76 - "test_api.py"
Cohesion: 0.32
Nodes (5): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth()

### Community 78 - "test_docs.py"
Cohesion: 0.48
Nodes (4): load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 79 - "feature_result"
Cohesion: 0.29
Nodes (7): conversation_bookmark(), conversation_history(), conversation_history_restore(), conversation_trash_change(), feature_result(), folder_overview(), folder_overview_edit()

## Knowledge Gaps
- **1 isolated node(s):** `memora-mcp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 463 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Memora` connect `Memora buildout plan` to `frontend.test.cjs`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.289) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **What connects `memora-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `create_app` be split into smaller, more focused modules?**
  _Cohesion score 0.04 - nodes in this community are weakly interconnected._
- **Why does `HTTP example (PowerShell)` connect `HTTP example (PowerShell)` to `Memora buildout plan`?**
  _High betweenness centrality (0.262) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `MemoryService` (e.g. with `generate()` and `IdentityRegistry`) actually correct?**
  _`MemoryService` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `SharedContext` be split into smaller, more focused modules?**
  _Cohesion score 0.06288448393711552 - nodes in this community are weakly interconnected._