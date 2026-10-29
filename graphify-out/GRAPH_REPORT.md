# Graph Report - Memora  (2026-10-29)

## Corpus Check
- 105 files · ~99,079 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: .css 4, (none) 3, .jsonl 2)

## Summary
- 1314 nodes · 3286 edges · 70 communities (61 shown, 9 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 353 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fdb2f153`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryError
- Lakebase Postgres
- StoreInput
- create_app
- SharedContext
- test_incident_assistant.py
- connect_neon.py
- Memora buildout plan
- check_docs.py
- api.py
- app.js
- test_incidents_domain.py
- test_incident_provider.py
- buildout_demo.py
- remote.py
- test_console.py
- StorageError
- shared-app.js
- incident_insights.py
- shared_workspace.test.cjs
- test_incident_insights.py
- create_mcp
- create_server
- copy
- Benchmarks
- threading
- workspace_result
- test_incidents_api.py
- incidents.js
- incidents.test.cjs
- Semantic Vector Search
- package.json
- Claimable Neon
- json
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
- Handler
- Memora
- mcp_server.py
- IncidentAssistant
- IdentityRegistry
- Retrieval and evaluation
- pull_request_template.md
- hybrid-search.md
- Operations runbook
- Investigate with the shared ticket AI
- Full-Text Search with BM25 Ranking
- HTTP example (PowerShell)
- AGENTS.md
- incidents.py
- RUNNING.md
- Setup Flow
- memora-mcp
- Handler
- Troubleshooting and Neon-Specific Performance
- Live software incidents

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 126 edges
2. `MemoryError` - 108 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 66 edges
5. `IncidentStore` - 55 edges
6. `StrictModel` - 45 edges
7. `create_incident()` - 45 edges
8. `utcnow()` - 37 edges
9. `IncidentChatInput` - 36 edges
10. `SharedContext` - 35 edges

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

## Communities (70 total, 9 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.07
Nodes (21): MemoryError, IncidentStore, RelatedCheck, _Update, utcnow(), MemoryService, mutate(), mutate() (+13 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.15
Nodes (13): Autoscaling, Branching, Connection Pooling, Gotchas, Instant Restore, IP Allow Lists, Lakebase Postgres, Lakebase Search (+5 more)

### Community 2 - "StoreInput"
Cohesion: 0.07
Nodes (44): memory_propose(), AccessRules, PerspectiveInput, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_agent_management_persists_and_revokes_existing_identity(), test_evaluation_runs_are_persisted_and_scoped() (+36 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (6): create_app(), identity(), incident_actor(), incident_writer(), memory_graph_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.09
Nodes (9): SharedContext, team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_sharing_setting_is_captured_when_reply_starts() (+1 more)

### Community 5 - "test_incident_assistant.py"
Cohesion: 0.19
Nodes (21): auth(), chat(), chat_app(), create_incident(), events(), model_stub(), path(), responder() (+13 more)

### Community 6 - "connect_neon.py"
Cohesion: 0.21
Nodes (3): connection_urls(), inspect(), main()

### Community 7 - "Memora buildout plan"
Cohesion: 0.15
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 8 - "check_docs.py"
Cohesion: 0.19
Nodes (3): check(), Links, main()

### Community 9 - "api.py"
Cohesion: 0.13
Nodes (19): FixAttemptChange, _Review, AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, LifecycleInput (+11 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "test_incidents_domain.py"
Cohesion: 0.06
Nodes (64): ChatTurn, _Document, _FixAttempt, FixAttemptInput, HypothesisReview, _Incident, IncidentChange, IncidentChatInput (+56 more)

### Community 12 - "test_incident_provider.py"
Cohesion: 0.15
Nodes (7): storage_info(), provider(), test_broken_local_streams_fail_instead_of_completing_a_partial_reply(), test_compatible_provider_limits_reply_and_has_no_chat_side_effects(), test_local_stream_uses_supplied_ticket_messages_without_workspace_memory(), response(), test_structured_review_sends_native_schema_and_uses_deterministic_temperature()

### Community 13 - "buildout_demo.py"
Cohesion: 0.16
Nodes (7): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory(), test_authenticated_remote_mcp_and_revocation()

### Community 14 - "remote.py"
Cohesion: 0.14
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 15 - "test_console.py"
Cohesion: 0.14
Nodes (13): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), call(), console(), headers() (+5 more)

### Community 16 - "StorageError"
Cohesion: 0.15
Nodes (12): migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), SemanticSearch, JsonStorage (+4 more)

### Community 17 - "shared-app.js"
Cohesion: 0.06
Nodes (52): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+44 more)

### Community 18 - "incident_insights.py"
Cohesion: 0.19
Nodes (7): _Assessment, IncidentInsights, previous_fix(), ranked_candidates(), terms(), _Review, words()

### Community 19 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 20 - "test_incident_insights.py"
Cohesion: 0.19
Nodes (31): add(), auth(), catch_up(), configure(), create(), current(), historical_fix(), insights_app() (+23 more)

### Community 21 - "create_mcp"
Cohesion: 0.13
Nodes (28): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+20 more)

### Community 22 - "create_server"
Cohesion: 0.23
Nodes (6): create_server(), authenticated(), end_headers(), __init__(), send_head(), main()

### Community 23 - "copy"
Cohesion: 0.13
Nodes (14): do_chat(), format_shared(), llm(), log_event(), run_inference(), run_summarizer(), snapshot(), do_chat() (+6 more)

### Community 24 - "Benchmarks"
Cohesion: 0.33
Nodes (3): incident_chat_stream(), events(), Benchmarks

### Community 25 - "threading"
Cohesion: 0.48
Nodes (4): load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 27 - "test_incidents_api.py"
Cohesion: 0.11
Nodes (33): anyio_backend(), service(), add(), auth(), create(), human(), incident_app(), incident_body() (+25 more)

### Community 28 - "incidents.js"
Cohesion: 0.17
Nodes (40): acceptChatIncident(), activeChatPending(), activeRelatedPending(), askTicketAI(), attemptMode(), authorText(), badge(), captureAttemptDrafts() (+32 more)

### Community 29 - "incidents.test.cjs"
Cohesion: 0.10
Nodes (22): addEntry(), assert, chatRecord(), chatTurn(), copy(), current(), fixAttempt(), fixture (+14 more)

### Community 30 - "Semantic Vector Search"
Cohesion: 0.22
Nodes (9): Build the Index, Contents, Create the Extension, Prepare Embeddings, Query, Semantic Vector Search, Tune Search, Tune the Index (+1 more)

### Community 31 - "package.json"
Cohesion: 0.11
Nodes (16): dependencies, @neon/config, @neon/env, devDependencies, jsdom, prettier, name, private (+8 more)

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "json"
Cohesion: 0.16
Nodes (9): on_page_markdown(), on_pre_build(), main(), request(), backlog(), fence(), generate(), write() (+1 more)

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
Cohesion: 0.15
Nodes (13): Catch-up and related tickets (2026-10-21), Implementation progress, Investigation guidance and fix outcomes (2026-10-29), Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared graph readability pass, Shared ticket AI (2026-10-08) (+5 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.20
Nodes (9): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Live software incidents, 2026-10-08 — Shared ticket AI, 2026-10-21 — Catch-up and related incidents, 2026-10-29 — Investigation guidance and fix outcomes, Changelog (+1 more)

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

### Community 48 - "Memora"
Cohesion: 0.17
Nodes (12): Access rules, Connect an MCP client, Developer interfaces, Evaluation and tests, Integration APIs, Internal documentation platform, Live software incidents, Memora (+4 more)

### Community 49 - "mcp_server.py"
Cohesion: 0.14
Nodes (5): ConsoleBridge, ToolCall, ClaimOperation, envelope(), TracedMCP

### Community 50 - "IncidentAssistant"
Cohesion: 0.11
Nodes (20): clip(), fit_excerpt(), IncidentAssistant, include_related(), IncidentCreate, get_incident_provider(), incident_actor(), incident_attempt() (+12 more)

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 54 - "hybrid-search.md"
Cohesion: 0.38
Nodes (3): Adapt the Hybrid Search, Hybrid Search, RRF Example

### Community 55 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 56 - "Investigate with the shared ticket AI"
Cohesion: 0.25
Nodes (8): Loki-compatible read API, Observability, Catch me up, Investigate with the shared ticket AI, Similar tickets and earlier fixes, Suggest next steps, Track fix attempts and outcomes, start()

### Community 58 - "Full-Text Search with BM25 Ranking"
Cohesion: 0.33
Nodes (6): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

### Community 61 - "incidents.py"
Cohesion: 0.13
Nodes (9): evaluate(), score(), _Actor, _Author, Config, identities(), test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria() (+1 more)

### Community 64 - "Setup Flow"
Cohesion: 0.33
Nodes (6): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Setup Flow, When to use pooled vs direct connections

### Community 67 - "Troubleshooting and Neon-Specific Performance"
Cohesion: 0.33
Nodes (6): Choose CLI or MCP, Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Troubleshooting and Neon-Specific Performance

### Community 68 - "Live software incidents"
Cohesion: 0.33
Nodes (6): Direct agent updates, Live software incidents, Manage status and resolution, Record evidence and coordinate work, Start an investigation, Workspace and persistence

## Knowledge Gaps
- **206 isolated node(s):** `name`, `private`, `test`, `format`, `check` (+201 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 417 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `MemoryError`, `StoreInput`, `SharedContext`, `test_incident_assistant.py`, `api.py`, `test_incidents_domain.py`, `test_incident_provider.py`, `remote.py`, `test_console.py`, `StorageError`, `incident_insights.py`, `test_incident_insights.py`, `create_mcp`, `Benchmarks`, `workspace_result`, `test_incidents_api.py`, `json`, `mcp_server.py`, `IncidentAssistant`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.209) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `ToolCall`) actually correct?**
  _`create_app()` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `name`, `private`, `test` to the rest of the system?**
  _206 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.06613861386138614 - nodes in this community are weakly interconnected._
- **Why does `Memora` connect `Memora` to `progress.md`, `HTTP example (PowerShell)`, `frontend.test.cjs`?**
  _High betweenness centrality (0.180) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 29 INFERRED edges - model-reasoned connections that need verification._
- **Should `StoreInput` be split into smaller, more focused modules?**
  _Cohesion score 0.06538461538461539 - nodes in this community are weakly interconnected._