# Graph Report - Memora  (2026-10-08)

## Corpus Check
- 98 files · ~73,110 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: .css 4, (none) 3, .jsonl 2)

## Summary
- 1053 nodes · 2405 edges · 66 communities (55 shown, 11 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 243 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c5682b8b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryError
- Lakebase Postgres
- test_service.py
- create_app
- SharedContext
- shared-context-prototype/server.py
- deploy/server.py
- Memora buildout plan
- Neon
- api.py
- app.js
- IncidentStore
- json
- buildout_demo.py
- remote.py
- test_console.py
- cli.py
- shared-app.js
- IdentityRegistry
- shared_workspace.test.cjs
- SemanticSearch
- create_mcp
- service.py
- scripts/shared-context-prototype/server.py
- auth.py
- test_docs.py
- workspace_result
- test_incidents_api.py
- incidents.js
- incidents.test.cjs
- incidents.py
- package.json
- Claimable Neon
- postgres.py
- Architecture
- Shared chats. Connected context.
- Neon storage
- Implementation progress
- Access and identity
- Connecting agents
- Changelog
- Maintaining these docs
- Deploy the documentation separately
- Start the shared workspace
- Memory, conflicts, and time
- Testing and releases
- frontend.test.cjs
- pytest
- Memora
- console.py
- StoreInput
- Retrieval and evaluation
- pull_request_template.md
- protocol.py
- Operations runbook
- Live software incidents
- conftest.py
- HTTP example (PowerShell)
- AGENTS.md
- scripts
- RUNNING.md
- memora-mcp

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 113 edges
2. `MemoryError` - 85 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 54 edges
5. `StrictModel` - 36 edges
6. `StoreInput` - 34 edges
7. `utcnow()` - 32 edges
8. `IdentityRegistry` - 30 edges
9. `IncidentStore` - 28 edges
10. `StorageError` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Updating Skills` --references--> `add()`  [INFERRED]
  .agents/skills/neon/SKILL.md → tests/test_incidents_api.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `Perspectives and time` --references--> `memory()`  [INFERRED]
  README.md → tests/frontend.test.cjs
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py

## Import Cycles
- None detected.

## Communities (66 total, 11 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.10
Nodes (16): MemoryError, utcnow(), MemoryService, mutate(), mutate(), mutate(), read(), mutate() (+8 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.04
Nodes (43): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+35 more)

### Community 2 - "test_service.py"
Cohesion: 0.18
Nodes (18): AccessRules, PerspectiveInput, shared(), test_archive_timestamps_read_only_and_restart(), test_claimed_identity_cannot_spoof_creator(), test_conflict_resolution_versioning_history_and_reopening(), test_corrupt_json_fails_closed_without_overwrite(), test_missing_file_fails_closed() (+10 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (7): create_app(), identity(), incident_actor(), incident_writer(), memory_graph_propose(), memory_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.10
Nodes (9): SharedContext, team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_sharing_setting_is_captured_when_reply_starts() (+1 more)

### Community 5 - "shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 6 - "deploy/server.py"
Cohesion: 0.15
Nodes (6): create_server(), authenticated(), end_headers(), __init__(), send_head(), main()

### Community 7 - "Memora buildout plan"
Cohesion: 0.15
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - "api.py"
Cohesion: 0.17
Nodes (22): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, ClaimOperation, CommitGraphInput, LifecycleInput (+14 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "IncidentStore"
Cohesion: 0.10
Nodes (24): IncidentChange, IncidentStore, IncidentUpdate, _Update, StorageError, assert_error(), create_incident(), store() (+16 more)

### Community 12 - "json"
Cohesion: 0.24
Nodes (3): main(), request(), main()

### Community 13 - "buildout_demo.py"
Cohesion: 0.16
Nodes (7): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory(), test_authenticated_remote_mcp_and_revocation()

### Community 14 - "remote.py"
Cohesion: 0.08
Nodes (6): check(), Links, main(), MCPPathOnly, RegistryVerifier, remote_app()

### Community 15 - "test_console.py"
Cohesion: 0.14
Nodes (13): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), call(), console(), headers() (+5 more)

### Community 16 - "cli.py"
Cohesion: 0.23
Nodes (7): migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), JsonStorage

### Community 17 - "shared-app.js"
Cohesion: 0.16
Nodes (25): Provision services with neon config, accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames (+17 more)

### Community 19 - "shared_workspace.test.cjs"
Cohesion: 0.12
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 21 - "create_mcp"
Cohesion: 0.12
Nodes (30): IncidentCreate, create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts() (+22 more)

### Community 22 - "service.py"
Cohesion: 0.18
Nodes (6): on_page_markdown(), on_pre_build(), backlog(), fence(), generate(), write()

### Community 23 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 24 - "auth.py"
Cohesion: 0.17
Nodes (8): Benchmarks, evaluate(), score(), Config, test_evaluation_runs_are_persisted_and_scoped(), test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 25 - "test_docs.py"
Cohesion: 0.48
Nodes (4): load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 27 - "test_incidents_api.py"
Cohesion: 0.15
Nodes (23): add(), auth(), create(), human(), incident_app(), incident_body(), test_bearer_agents_cannot_inherit_human_management_from_a_cookie(), test_browser_mutations_reject_cross_origin_requests() (+15 more)

### Community 28 - "incidents.js"
Cohesion: 0.23
Nodes (26): authorText(), badge(), captureDraft(), captureReviews(), composerMode(), dateText(), element(), fillSources() (+18 more)

### Community 29 - "incidents.test.cjs"
Cohesion: 0.13
Nodes (16): addEntry(), assert, copy(), current(), fixture, fs, generated, html (+8 more)

### Community 30 - "incidents.py"
Cohesion: 0.16
Nodes (6): _Actor, _Author, _Document, HypothesisReview, _Incident, _Review

### Community 31 - "package.json"
Cohesion: 0.14
Nodes (12): dependencies, @neon/config, @neon/env, devDependencies, jsdom, prettier, name, private (+4 more)

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "postgres.py"
Cohesion: 0.21
Nodes (5): connection_urls(), inspect(), main(), postgres(), test_neon_cutover_preserves_other_tables_and_refuses_nonempty_target()

### Community 34 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "Neon storage"
Cohesion: 0.29
Nodes (5): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected

### Community 37 - "Implementation progress"
Cohesion: 0.20
Nodes (10): Implementation progress, Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared graph readability pass, Shared workspace rebuild (2026-09-26), Software incident mode (2026-10-08), Team workspace and graph repair (+2 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.29
Nodes (6): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Live software incidents, Changelog, Initial MVP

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

### Community 46 - "frontend.test.cjs"
Cohesion: 0.19
Nodes (12): assert, fs, html, { JSDOM }, memory(), ok(), script, setup() (+4 more)

### Community 47 - "pytest"
Cohesion: 0.28
Nodes (10): shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_agent_management_persists_and_revokes_existing_identity(), test_expiry_supersession_and_historical_acl(), test_idempotency_is_atomic_scoped_and_rejects_changed_payload(), test_product_contract_query_diff_commit_and_forget(), test_release_graph_isolated_branches_conservative_merge_and_revert(), test_rotated_console_token_rebinds_cached_sdk_server() (+2 more)

### Community 48 - "Memora"
Cohesion: 0.15
Nodes (13): Access rules, Connect an MCP client, Developer interfaces, Evaluation and tests, Integration APIs, Internal documentation platform, Live software incidents, Memora (+5 more)

### Community 50 - "StoreInput"
Cohesion: 0.25
Nodes (3): StoreInput, test_invalid_event_inputs(), test_rejects_invalid_acl()

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 55 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 56 - "Live software incidents"
Cohesion: 0.33
Nodes (6): Direct agent updates, Live software incidents, Manage status and resolution, Record evidence and coordinate work, Start an investigation, Workspace and persistence

### Community 58 - "conftest.py"
Cohesion: 0.60
Nodes (3): anyio_backend(), identities(), service()

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

### Community 61 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, check, format, test

## Knowledge Gaps
- **197 isolated node(s):** `name`, `private`, `test`, `format`, `check` (+192 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 371 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `MemoryError`, `test_service.py`, `SharedContext`, `test_incidents_api.py`, `api.py`, `IncidentStore`, `remote.py`, `test_console.py`, `cli.py`, `console.py`, `StoreInput`, `pytest`, `create_mcp`, `service.py`, `auth.py`, `workspace_result`, `HTTP example (PowerShell)`, `incidents.py`?**
  _High betweenness centrality (0.233) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `ToolCall`) actually correct?**
  _`create_app()` has 27 INFERRED edges - model-reasoned connections that need verification._
- **What connects `name`, `private`, `test` to the rest of the system?**
  _197 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.10259122157588578 - nodes in this community are weakly interconnected._
- **Why does `Memora` connect `Memora` to `progress.md`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.206) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Should `Lakebase Postgres` be split into smaller, more focused modules?**
  _Cohesion score 0.04440333024976873 - nodes in this community are weakly interconnected._