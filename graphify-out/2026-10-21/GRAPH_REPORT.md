# Graph Report - Memora  (2026-10-08)

## Corpus Check
- 101 files · ~81,711 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: .css 4, (none) 3, .jsonl 2)

## Summary
- 1148 nodes · 2712 edges · 66 communities (54 shown, 12 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 292 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c5682b8b`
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
- Neon
- api.py
- app.js
- test_incidents_domain.py
- json
- buildout_demo.py
- remote.py
- test_console.py
- StorageError
- shared-app.js
- check_docs.py
- shared_workspace.test.cjs
- Semantic Vector Search
- create_mcp
- service.py
- scripts/shared-context-prototype/server.py
- benchmarks.py
- test_docs.py
- workspace_result
- test_incidents_api.py
- incidents.js
- incidents.test.cjs
- incidents.py
- package.json
- Claimable Neon
- os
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
- hybrid-search.md
- Memora
- console.py
- IncidentAssistant
- Full-Text Search with BM25 Ranking
- Retrieval and evaluation
- pull_request_template.md
- protocol.py
- Setup Flow
- Troubleshooting and Neon-Specific Performance
- provider
- HTTP example (PowerShell)
- AGENTS.md
- incident_chat_stream
- RUNNING.md
- memora-mcp

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 118 edges
2. `MemoryError` - 94 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 58 edges
5. `IncidentStore` - 39 edges
6. `StrictModel` - 38 edges
7. `utcnow()` - 35 edges
8. `StoreInput` - 34 edges
9. `SharedContext` - 33 edges
10. `StorageError` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Updating Skills` --references--> `add()`  [INFERRED]
  .agents/skills/neon/SKILL.md → tests/test_incidents_api.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py

## Import Cycles
- None detected.

## Communities (66 total, 12 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.06
Nodes (24): IdentityRegistry, MemoryError, evaluate(), score(), User, utcnow(), SemanticSearch, MemoryService (+16 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.15
Nodes (13): Autoscaling, Branching, Connection Pooling, Gotchas, Instant Restore, IP Allow Lists, Lakebase Postgres, Lakebase Search (+5 more)

### Community 2 - "StoreInput"
Cohesion: 0.08
Nodes (30): AccessRules, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_agent_management_persists_and_revokes_existing_identity(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl(), test_idempotency_is_atomic_scoped_and_rejects_changed_payload() (+22 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (7): create_app(), identity(), incident_actor(), incident_writer(), memory_graph_propose(), memory_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.09
Nodes (9): SharedContext, team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_sharing_setting_is_captured_when_reply_starts() (+1 more)

### Community 5 - "test_incident_assistant.py"
Cohesion: 0.19
Nodes (21): auth(), chat(), chat_app(), create_incident(), events(), model_stub(), path(), responder() (+13 more)

### Community 6 - "connect_neon.py"
Cohesion: 0.53
Nodes (3): connection_urls(), inspect(), main()

### Community 7 - "Memora buildout plan"
Cohesion: 0.15
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 8 - "Neon"
Cohesion: 0.05
Nodes (37): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+29 more)

### Community 9 - "api.py"
Cohesion: 0.16
Nodes (24): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, ClaimOperation, CommitGraphInput, Config (+16 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "test_incidents_domain.py"
Cohesion: 0.08
Nodes (41): HypothesisReview, IncidentChange, IncidentChatInput, IncidentStore, IncidentUpdate, _Update, assert_error(), create_incident() (+33 more)

### Community 12 - "json"
Cohesion: 0.15
Nodes (6): main(), request(), test_broken_local_streams_fail_instead_of_completing_a_partial_reply(), test_compatible_provider_limits_reply_and_has_no_chat_side_effects(), test_local_stream_uses_supplied_ticket_messages_without_workspace_memory(), response()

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
Cohesion: 0.22
Nodes (9): migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), JsonStorage, StorageError (+1 more)

### Community 17 - "shared-app.js"
Cohesion: 0.16
Nodes (25): Provision services with neon config, accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames (+17 more)

### Community 18 - "check_docs.py"
Cohesion: 0.17
Nodes (3): check(), Links, main()

### Community 19 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 20 - "Semantic Vector Search"
Cohesion: 0.22
Nodes (9): Build the Index, Contents, Create the Extension, Prepare Embeddings, Query, Semantic Vector Search, Tune Search, Tune the Index (+1 more)

### Community 21 - "create_mcp"
Cohesion: 0.12
Nodes (31): IncidentCreate, create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts() (+23 more)

### Community 22 - "service.py"
Cohesion: 0.15
Nodes (6): on_page_markdown(), on_pre_build(), backlog(), fence(), generate(), write()

### Community 23 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.06
Nodes (24): create_server(), authenticated(), end_headers(), __init__(), send_head(), main(), do_chat(), format_shared() (+16 more)

### Community 25 - "test_docs.py"
Cohesion: 0.48
Nodes (4): load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 27 - "test_incidents_api.py"
Cohesion: 0.12
Nodes (27): anyio_backend(), identities(), service(), add(), auth(), create(), human(), incident_app() (+19 more)

### Community 28 - "incidents.js"
Cohesion: 0.20
Nodes (32): acceptChatIncident(), activeChatPending(), askTicketAI(), authorText(), badge(), captureDraft(), captureReviews(), chatAnchor() (+24 more)

### Community 29 - "incidents.test.cjs"
Cohesion: 0.10
Nodes (18): addEntry(), assert, chatRecord(), chatTurn(), copy(), current(), fixture, fs (+10 more)

### Community 30 - "incidents.py"
Cohesion: 0.14
Nodes (7): clip(), _Actor, _Author, ChatTurn, _Document, _Incident, _Review

### Community 31 - "package.json"
Cohesion: 0.11
Nodes (16): dependencies, @neon/config, @neon/env, devDependencies, jsdom, prettier, name, private (+8 more)

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "os"
Cohesion: 0.26
Nodes (3): main(), postgres(), test_neon_cutover_preserves_other_tables_and_refuses_nonempty_target()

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
Cohesion: 0.18
Nodes (11): Implementation progress, Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared graph readability pass, Shared ticket AI (2026-10-08), Shared workspace rebuild (2026-09-26), Software incident mode (2026-10-08) (+3 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.25
Nodes (7): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Live software incidents, 2026-10-08 — Shared ticket AI, Changelog, Initial MVP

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

### Community 47 - "hybrid-search.md"
Cohesion: 0.38
Nodes (3): Adapt the Hybrid Search, Hybrid Search, RRF Example

### Community 48 - "Memora"
Cohesion: 0.17
Nodes (12): Access rules, Connect an MCP client, Developer interfaces, Evaluation and tests, Integration APIs, Internal documentation platform, Live software incidents, Memora (+4 more)

### Community 51 - "Full-Text Search with BM25 Ranking"
Cohesion: 0.33
Nodes (6): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 55 - "Setup Flow"
Cohesion: 0.33
Nodes (6): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Setup Flow, When to use pooled vs direct connections

### Community 56 - "Troubleshooting and Neon-Specific Performance"
Cohesion: 0.33
Nodes (6): Choose CLI or MCP, Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Troubleshooting and Neon-Specific Performance

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

## Knowledge Gaps
- **199 isolated node(s):** `name`, `private`, `test`, `format`, `check` (+194 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 390 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `MemoryError`, `StoreInput`, `SharedContext`, `test_incident_assistant.py`, `api.py`, `test_incidents_domain.py`, `remote.py`, `test_console.py`, `StorageError`, `create_mcp`, `service.py`, `benchmarks.py`, `workspace_result`, `test_incidents_api.py`, `console.py`, `IncidentAssistant`, `provider`, `HTTP example (PowerShell)`, `incident_chat_stream`?**
  _High betweenness centrality (0.197) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `ToolCall`) actually correct?**
  _`create_app()` has 28 INFERRED edges - model-reasoned connections that need verification._
- **What connects `name`, `private`, `test` to the rest of the system?**
  _199 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.06330625895843286 - nodes in this community are weakly interconnected._
- **Why does `MemoryService` connect `MemoryError` to `os`, `StoreInput`, `api.py`, `StorageError`, `service.py`, `test_incidents_api.py`?**
  _High betweenness centrality (0.156) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `StoreInput` be split into smaller, more focused modules?**
  _Cohesion score 0.0841813135985199 - nodes in this community are weakly interconnected._