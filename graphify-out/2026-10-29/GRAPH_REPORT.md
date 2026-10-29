# Graph Report - Memora  (2026-10-21)

## Corpus Check
- 103 files · ~91,148 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: .css 4, (none) 3, .jsonl 2)

## Summary
- 1244 nodes · 3051 edges · 71 communities (60 shown, 11 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 314 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5813d544`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryService
- Lakebase Postgres
- StoreInput
- create_app
- SharedContext
- test_incident_assistant.py
- json
- Memora buildout plan
- Neon
- api.py
- app.js
- test_incidents_domain.py
- shared_context.py
- buildout_demo.py
- remote.py
- test_console.py
- StorageError
- shared-app.js
- incident_insights.py
- shared_workspace.test.cjs
- test_incident_insights.py
- create_mcp
- service.py
- scripts/shared-context-prototype/server.py
- Benchmarks
- threading
- workspace_result
- test_incidents_api.py
- incidents.js
- incidents.test.cjs
- incidents.py
- package.json
- Claimable Neon
- pathlib
- Architecture
- Shared chats. Connected context.
- Operations runbook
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
- ._operate
- Memora
- mcp_server.py
- IncidentAssistant
- IdentityRegistry
- Retrieval and evaluation
- pull_request_template.md
- pytest
- .retrieve
- Live software incidents
- provider
- HTTP example (PowerShell)
- AGENTS.md
- evaluation.py
- RUNNING.md
- MemoryError
- memora-mcp
- Handler
- Neon Infrastructure as Code
- conftest.py
- Getting Started with Neon

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 121 edges
2. `MemoryError` - 102 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 62 edges
5. `IncidentStore` - 47 edges
6. `StrictModel` - 43 edges
7. `create_incident()` - 41 edges
8. `utcnow()` - 37 edges
9. `StoreInput` - 34 edges
10. `SharedContext` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Catch me up` --references--> `catch_up()`  [INFERRED]
  docs/incidents.md → tests/test_incident_insights.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py

## Import Cycles
- None detected.

## Communities (71 total, 11 thin omitted)

### Community 0 - "MemoryService"
Cohesion: 0.26
Nodes (4): utcnow(), MemoryService, redact(), new_id()

### Community 1 - "Lakebase Postgres"
Cohesion: 0.04
Nodes (43): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+35 more)

### Community 2 - "StoreInput"
Cohesion: 0.16
Nodes (21): memory_propose(), PerspectiveInput, StoreInput, shared(), test_archive_timestamps_read_only_and_restart(), test_claimed_identity_cannot_spoof_creator(), test_conflict_resolution_versioning_history_and_reopening(), test_corrupt_json_fails_closed_without_overwrite() (+13 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (6): create_app(), identity(), incident_actor(), incident_writer(), memory_graph_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.09
Nodes (9): SharedContext, team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_sharing_setting_is_captured_when_reply_starts() (+1 more)

### Community 5 - "test_incident_assistant.py"
Cohesion: 0.19
Nodes (21): auth(), chat(), chat_app(), create_incident(), events(), model_stub(), path(), responder() (+13 more)

### Community 6 - "json"
Cohesion: 0.33
Nodes (5): main(), request(), connection_urls(), inspect(), main()

### Community 7 - "Memora buildout plan"
Cohesion: 0.15
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 8 - "Neon"
Cohesion: 0.11
Nodes (18): Architecture: How to Use Neon, Backend Primitives, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Gotchas, How checkout composes with neon.ts (+10 more)

### Community 9 - "api.py"
Cohesion: 0.14
Nodes (18): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, Config, LifecycleInput, MemoryCommitInput (+10 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "test_incidents_domain.py"
Cohesion: 0.07
Nodes (56): IncidentChange, IncidentChatInput, IncidentStore, IncidentUpdate, RelatedCheck, _Update, assert_error(), create_incident() (+48 more)

### Community 12 - "shared_context.py"
Cohesion: 0.16
Nodes (5): test_broken_local_streams_fail_instead_of_completing_a_partial_reply(), test_compatible_provider_limits_reply_and_has_no_chat_side_effects(), test_local_stream_uses_supplied_ticket_messages_without_workspace_memory(), response(), test_structured_review_sends_native_schema_and_uses_deterministic_temperature()

### Community 13 - "buildout_demo.py"
Cohesion: 0.18
Nodes (6): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory()

### Community 14 - "remote.py"
Cohesion: 0.05
Nodes (12): create_server(), authenticated(), end_headers(), __init__(), send_head(), check(), Links, main() (+4 more)

### Community 15 - "test_console.py"
Cohesion: 0.14
Nodes (13): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), call(), console(), headers() (+5 more)

### Community 16 - "StorageError"
Cohesion: 0.18
Nodes (11): migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), JsonStorage, StorageError (+3 more)

### Community 17 - "shared-app.js"
Cohesion: 0.17
Nodes (23): accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames, inspectNode() (+15 more)

### Community 18 - "incident_insights.py"
Cohesion: 0.17
Nodes (8): clip(), _Assessment, IncidentInsights, previous_fix(), ranked_candidates(), terms(), _Review, words()

### Community 19 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 20 - "test_incident_insights.py"
Cohesion: 0.19
Nodes (31): add(), auth(), catch_up(), configure(), create(), current(), historical_fix(), insights_app() (+23 more)

### Community 21 - "create_mcp"
Cohesion: 0.11
Nodes (37): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), get_incident_provider() (+29 more)

### Community 22 - "service.py"
Cohesion: 0.21
Nodes (5): backlog(), fence(), generate(), write(), test_authenticated_remote_mcp_and_revocation()

### Community 23 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.11
Nodes (16): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+8 more)

### Community 24 - "Benchmarks"
Cohesion: 0.33
Nodes (3): incident_chat_stream(), events(), Benchmarks

### Community 25 - "threading"
Cohesion: 0.43
Nodes (4): load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 27 - "test_incidents_api.py"
Cohesion: 0.15
Nodes (24): add(), auth(), create(), human(), incident_app(), incident_body(), test_bearer_agents_cannot_inherit_human_management_from_a_cookie(), test_browser_mutations_reject_cross_origin_requests() (+16 more)

### Community 28 - "incidents.js"
Cohesion: 0.18
Nodes (36): acceptChatIncident(), activeChatPending(), activeRelatedPending(), askTicketAI(), authorText(), badge(), captureDraft(), captureReviews() (+28 more)

### Community 29 - "incidents.test.cjs"
Cohesion: 0.10
Nodes (20): addEntry(), assert, chatRecord(), chatTurn(), copy(), current(), fixture, fs (+12 more)

### Community 30 - "incidents.py"
Cohesion: 0.12
Nodes (9): _Actor, _Author, ChatTurn, _Document, HypothesisReview, _Incident, IncidentCreate, RelatedMatch (+1 more)

### Community 31 - "package.json"
Cohesion: 0.11
Nodes (16): dependencies, @neon/config, @neon/env, devDependencies, jsdom, prettier, name, private (+8 more)

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "pathlib"
Cohesion: 0.26
Nodes (3): on_page_markdown(), on_pre_build(), main()

### Community 34 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "Operations runbook"
Cohesion: 0.14
Nodes (12): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected, Back up, Common failures, Credential handling (+4 more)

### Community 37 - "Implementation progress"
Cohesion: 0.17
Nodes (12): Catch-up and related tickets (2026-10-21), Implementation progress, Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared graph readability pass, Shared ticket AI (2026-10-08), Shared workspace rebuild (2026-09-26) (+4 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.22
Nodes (8): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Live software incidents, 2026-10-08 — Shared ticket AI, 2026-10-21 — Catch-up and related incidents, Changelog, Initial MVP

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
Cohesion: 0.15
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 47 - "._operate"
Cohesion: 0.20
Nodes (7): mutate(), mutate(), mutate(), mutate(), mutate(), mutate(), mutate()

### Community 48 - "Memora"
Cohesion: 0.17
Nodes (12): Access rules, Connect an MCP client, Developer interfaces, Evaluation and tests, Integration APIs, Internal documentation platform, Live software incidents, Memora (+4 more)

### Community 49 - "mcp_server.py"
Cohesion: 0.14
Nodes (5): ConsoleBridge, ToolCall, ClaimOperation, envelope(), TracedMCP

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 54 - "pytest"
Cohesion: 0.21
Nodes (12): AccessRules, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_agent_management_persists_and_revokes_existing_identity(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl(), test_idempotency_is_atomic_scoped_and_rejects_changed_payload(), test_product_contract_query_diff_commit_and_forget() (+4 more)

### Community 55 - ".retrieve"
Cohesion: 0.22
Nodes (3): read(), read(), test_postgres_concurrency_and_idempotency()

### Community 56 - "Live software incidents"
Cohesion: 0.17
Nodes (12): Loki-compatible read API, Observability, Catch me up, Direct agent updates, Investigate with the shared ticket AI, Live software incidents, Manage status and resolution, Record evidence and coordinate work (+4 more)

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

### Community 61 - "evaluation.py"
Cohesion: 0.29
Nodes (5): evaluate(), score(), test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 67 - "Neon Infrastructure as Code"
Cohesion: 0.29
Nodes (7): Branch configuration, Function env and `neon deploy`, Neon Infrastructure as Code, Provision services with neon config, Type-safe config: invalid setups don't compile, Type-safe env vars with parseEnv, preview()

### Community 69 - "conftest.py"
Cohesion: 0.60
Nodes (3): anyio_backend(), identities(), service()

### Community 70 - "Getting Started with Neon"
Cohesion: 0.50
Nodes (4): Getting Started with Neon, Getting Started with the Neon CLI, Getting Started with the Neon MCP Server, Useful CLI Commands

## Knowledge Gaps
- **202 isolated node(s):** `name`, `private`, `test`, `format`, `check` (+197 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 401 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `StoreInput`, `SharedContext`, `test_incident_assistant.py`, `api.py`, `test_incidents_domain.py`, `remote.py`, `test_console.py`, `StorageError`, `incident_insights.py`, `test_incident_insights.py`, `create_mcp`, `service.py`, `Benchmarks`, `workspace_result`, `test_incidents_api.py`, `incidents.py`, `mcp_server.py`, `IncidentAssistant`, `pytest`, `provider`, `HTTP example (PowerShell)`, `MemoryError`?**
  _High betweenness centrality (0.212) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `ToolCall`) actually correct?**
  _`create_app()` has 28 INFERRED edges - model-reasoned connections that need verification._
- **What connects `name`, `private`, `test` to the rest of the system?**
  _202 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Lakebase Postgres` be split into smaller, more focused modules?**
  _Cohesion score 0.04440333024976873 - nodes in this community are weakly interconnected._
- **Why does `Memora` connect `Memora` to `index.md`, `HTTP example (PowerShell)`, `frontend.test.cjs`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Should `create_app` be split into smaller, more focused modules?**
  _Cohesion score 0.03636363636363636 - nodes in this community are weakly interconnected._