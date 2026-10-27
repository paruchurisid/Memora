# Graph Report - Memora  (2026-10-08)

## Corpus Check
- 96 files · ~65,281 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 3, .css 3, .jsonl 2)

## Summary
- 935 nodes · 2071 edges · 54 communities (45 shown, 9 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 210 edges (avg confidence: 0.92)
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
- scripts/shared-context-prototype/server.py
- deploy/server.py
- Memora buildout plan
- Neon
- api.py
- app.js
- Semantic Vector Search
- Memora
- json
- create_mcp
- test_console.py
- Implementation progress
- shared-app.js
- IdentityRegistry
- frontend.test.cjs
- progress.md
- remote.py
- Architecture
- setupBuildout
- package.json
- team_app
- owned_participant
- shared_workspace.test.cjs
- library.js
- conversation_library.test.cjs
- console.py
- protocol.py
- Claimable Neon
- test_api.py
- Shared chats. Connected context.
- Neon storage
- Operations runbook
- Access and identity
- Connecting agents
- Changelog
- Maintaining these docs
- Deploy the documentation separately
- Start the shared workspace
- Memory, conflicts, and time
- devDependencies
- Retrieval and evaluation
- pull_request_template.md
- HTTP example (PowerShell)
- AGENTS.md
- RUNNING.md
- memora-mcp

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 103 edges
2. `MemoryError` - 76 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 46 edges
5. `StoreInput` - 34 edges
6. `SharedContext` - 33 edges
7. `IdentityRegistry` - 30 edges
8. `utcnow()` - 27 edges
9. `PerspectiveInput` - 27 edges
10. `StrictModel` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `Provision services with neon config` --references--> `preview()`  [INFERRED]
  .agents/skills/neon/SKILL.md → src/memora/static/shared-app.js
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py

## Import Cycles
- None detected.

## Communities (54 total, 9 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.07
Nodes (23): MemoryError, Benchmarks, evaluate(), score(), utcnow(), SemanticSearch, MemoryService, mutate() (+15 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.06
Nodes (28): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Autoscaling, Branching, Choose CLI or MCP, Connection Pooling (+20 more)

### Community 2 - "StoreInput"
Cohesion: 0.10
Nodes (32): memory_propose(), AccessRules, PerspectiveInput, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_agent_management_persists_and_revokes_existing_identity(), test_evaluation_runs_are_persisted_and_scoped() (+24 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (6): create_app(), conversation_library_edit(), conversation_library_read(), identity(), memory_graph_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.07
Nodes (13): archive(), text_field(), SharedContext, test_ai_summary_uses_only_archive_and_falls_back(), test_import_validation_snapshot_persistence_and_metadata(), test_private_archives_search_sharing_and_revocation(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats() (+5 more)

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.09
Nodes (18): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+10 more)

### Community 6 - "deploy/server.py"
Cohesion: 0.14
Nodes (6): create_server(), authenticated(), end_headers(), __init__(), send_head(), main()

### Community 7 - "Memora buildout plan"
Cohesion: 0.15
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (31): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+23 more)

### Community 9 - "api.py"
Cohesion: 0.17
Nodes (22): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, ClaimOperation, CommitGraphInput, LifecycleInput (+14 more)

### Community 10 - "app.js"
Cohesion: 0.18
Nodes (28): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+20 more)

### Community 11 - "Semantic Vector Search"
Cohesion: 0.10
Nodes (18): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+10 more)

### Community 12 - "Memora"
Cohesion: 0.17
Nodes (12): Access rules, Connect an MCP client, Conversation library, Developer interfaces, Evaluation and tests, Integration APIs, Internal documentation platform, Memora (+4 more)

### Community 13 - "json"
Cohesion: 0.06
Nodes (34): on_page_markdown(), on_pre_build(), data(), demo(), data(), demo(), main(), request() (+26 more)

### Community 14 - "create_mcp"
Cohesion: 0.15
Nodes (24): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+16 more)

### Community 15 - "test_console.py"
Cohesion: 0.29
Nodes (8): call(), console(), headers(), test_bridge_cannot_spoof_user_or_promote_viewer(), test_conflict_roundtrip_uses_same_memory_as_rest(), test_errors_are_visible_mcp_envelopes(), test_identity_does_not_disclose_token_or_other_users(), test_sdk_discovery_and_response_envelope()

### Community 16 - "Implementation progress"
Cohesion: 0.20
Nodes (10): Conversation library (2026-10-08), Implementation progress, Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared graph readability pass, Shared workspace rebuild (2026-09-26), Team workspace and graph repair (+2 more)

### Community 17 - "shared-app.js"
Cohesion: 0.17
Nodes (24): accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames, inspectNode() (+16 more)

### Community 18 - "IdentityRegistry"
Cohesion: 0.13
Nodes (6): IdentityRegistry, Config, User, anyio_backend(), identities(), service()

### Community 19 - "frontend.test.cjs"
Cohesion: 0.16
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 20 - "progress.md"
Cohesion: 0.22
Nodes (4): Change workflow, Local checks, Release independence, Testing and releases

### Community 21 - "remote.py"
Cohesion: 0.14
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 22 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 23 - "setupBuildout"
Cohesion: 0.22
Nodes (10): setupBuildout(), connected(), openAgent(), refreshActivity(), refreshAgents(), refreshRuns(), renderCall(), scoped() (+2 more)

### Community 24 - "package.json"
Cohesion: 0.13
Nodes (13): dependencies, @neon/config, @neon/env, name, private, scripts, check, format (+5 more)

### Community 26 - "owned_participant"
Cohesion: 0.21
Nodes (12): conversation_library_save(), owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset() (+4 more)

### Community 27 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 28 - "library.js"
Cohesion: 0.44
Nodes (12): escapeLibrary(), libraryApi(), libraryElement(), libraryFilters(), libraryPoll, libraryRecords, libraryStatus(), openArchiveDialog() (+4 more)

### Community 29 - "conversation_library.test.cjs"
Cohesion: 0.17
Nodes (7): assert, fs, html, { JSDOM }, record, script, { test }

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 34 - "test_api.py"
Cohesion: 0.32
Nodes (5): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth()

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "Neon storage"
Cohesion: 0.29
Nodes (5): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected

### Community 37 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.29
Nodes (6): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Conversation library, Changelog, Initial MVP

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

### Community 46 - "devDependencies"
Cohesion: 0.67
Nodes (3): devDependencies, jsdom, prettier

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

## Knowledge Gaps
- **192 isolated node(s):** `name`, `private`, `test`, `format`, `check` (+187 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 356 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Memora` connect `Memora` to `frontend.test.cjs`, `HTTP example (PowerShell)`, `progress.md`?**
  _High betweenness centrality (0.224) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `ToolCall`) actually correct?**
  _`create_app()` has 23 INFERRED edges - model-reasoned connections that need verification._
- **What connects `name`, `private`, `test` to the rest of the system?**
  _192 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.0723790976955534 - nodes in this community are weakly interconnected._
- **Why does `HTTP example (PowerShell)` connect `HTTP example (PowerShell)` to `MemoryError`, `Memora`?**
  _High betweenness centrality (0.210) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `Lakebase Postgres` be split into smaller, more focused modules?**
  _Cohesion score 0.0553306342780027 - nodes in this community are weakly interconnected._