# Graph Report - Memora  (2026-09-30)

## Corpus Check
- 101 files · ~72,518 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .css 3, .jsonl 2)

## Summary
- 947 nodes · 1913 edges · 57 communities (44 shown, 13 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 180 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `acfc3a9b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryError
- Lakebase Postgres
- StoreInput
- create_app
- SharedContext
- shared-context-prototype/server.py
- deploy/server.py
- Memora buildout plan
- Neon
- api.py
- app.js
- Semantic Vector Search
- shared_context.py
- buildout_demo.py
- What You Must Do When Invoked
- test_console.py
- cli.py
- shared-app.js
- IdentityRegistry
- shared_workspace.test.cjs
- SemanticSearch
- service.py
- scripts/shared-context-prototype/server.py
- score
- pytest
- workspace_result
- graphify reference: extra exports and benchmark
- Claimable Neon
- connect_neon.py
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
- graphify reference: add a URL and watch a folder
- graphify reference: commit hook and native CLAUDE.md integration
- graphify reference: incremental update and cluster-only
- Retrieval and evaluation
- pull_request_template.md
- Benchmarks
- graphify reference: GitHub clone and cross-repo merge
- graphify reference: transcribe video and audio
- HTTP example (PowerShell)
- AGENTS.md
- extraction-spec.md
- RUNNING.md
- memora-mcp

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 97 edges
2. `MemoryError` - 73 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 46 edges
5. `StoreInput` - 33 edges
6. `IdentityRegistry` - 30 edges
7. `utcnow()` - 27 edges
8. `PerspectiveInput` - 27 edges
9. `SharedContext` - 27 edges
10. `StrictModel` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `Provision services with neon config` --references--> `preview()`  [INFERRED]
  .agents/skills/neon/SKILL.md → src/memora/static/shared-app.js
- `Perspectives and time` --references--> `memory()`  [INFERRED]
  README.md → tests/frontend.test.cjs
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py

## Import Cycles
- None detected.

## Communities (57 total, 13 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.11
Nodes (14): MemoryError, utcnow(), MemoryService, mutate(), mutate(), mutate(), read(), mutate() (+6 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.05
Nodes (28): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Autoscaling, Branching, Choose CLI or MCP, Connection Pooling (+20 more)

### Community 2 - "StoreInput"
Cohesion: 0.09
Nodes (32): memory_propose(), AccessRules, PerspectiveInput, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl() (+24 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (4): create_app(), identity(), memory_graph_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.09
Nodes (8): SharedContext, team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_sharing_setting_is_captured_when_reply_starts()

### Community 5 - "shared-context-prototype/server.py"
Cohesion: 0.11
Nodes (11): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+3 more)

### Community 6 - "deploy/server.py"
Cohesion: 0.12
Nodes (5): create_server(), authenticated(), end_headers(), __init__(), send_head()

### Community 7 - "Memora buildout plan"
Cohesion: 0.07
Nodes (25): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+17 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (31): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+23 more)

### Community 9 - "api.py"
Cohesion: 0.05
Nodes (53): ConsoleBridge, ToolCall, create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive() (+45 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "Semantic Vector Search"
Cohesion: 0.10
Nodes (18): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+10 more)

### Community 13 - "buildout_demo.py"
Cohesion: 0.11
Nodes (7): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory(), test_authenticated_remote_mcp_and_revocation()

### Community 14 - "What You Must Do When Invoked"
Cohesion: 0.08
Nodes (24): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Part A - Structural extraction for code files (+16 more)

### Community 15 - "test_console.py"
Cohesion: 0.11
Nodes (18): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal, auth(), client(), test_http_lifecycle_and_identity_binding() (+10 more)

### Community 16 - "cli.py"
Cohesion: 0.17
Nodes (13): migrate(), main(), evaluate(), export_backup(), import_backup(), PostgresStorage, create_storage(), JsonStorage (+5 more)

### Community 17 - "shared-app.js"
Cohesion: 0.17
Nodes (24): accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames, inspectNode() (+16 more)

### Community 19 - "shared_workspace.test.cjs"
Cohesion: 0.05
Nodes (39): dependencies, @neon/config, @neon/env, devDependencies, jsdom, prettier, name, private (+31 more)

### Community 22 - "service.py"
Cohesion: 0.17
Nodes (4): backlog(), fence(), generate(), write()

### Community 23 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 24 - "score"
Cohesion: 0.50
Nodes (4): score(), test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 25 - "pytest"
Cohesion: 0.24
Nodes (6): identities(), service(), load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 29 - "graphify reference: extra exports and benchmark"
Cohesion: 0.22
Nodes (8): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7a - FalkorDB export (only if --falkordb or --falkordb-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "connect_neon.py"
Cohesion: 0.60
Nodes (3): connection_urls(), inspect(), main()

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
Cohesion: 0.22
Nodes (9): Implementation progress, Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared graph readability pass, Shared workspace rebuild (2026-09-26), Team workspace and graph repair, Verified on 2026-09-18 (+1 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.33
Nodes (5): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, Changelog, Initial MVP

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

### Community 48 - "graphify reference: add a URL and watch a folder"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 49 - "graphify reference: commit hook and native CLAUDE.md integration"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 50 - "graphify reference: incremental update and cluster-only"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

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
- **220 isolated node(s):** `name`, `private`, `test`, `format`, `check` (+215 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 389 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Memora` connect `Memora buildout plan` to `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.209) - this node is a cross-community bridge._
- **Why does `MemoryService` connect `MemoryError` to `StoreInput`, `api.py`, `cli.py`, `IdentityRegistry`, `SemanticSearch`, `service.py`, `pytest`?**
  _High betweenness centrality (0.204) - this node is a cross-community bridge._
- **Why does `HTTP example (PowerShell)` connect `HTTP example (PowerShell)` to `MemoryError`, `Memora buildout plan`?**
  _High betweenness centrality (0.200) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `ToolCall`) actually correct?**
  _`create_app()` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Are the 18 inferred relationships involving `MemoryService` (e.g. with `generate()` and `IdentityRegistry`) actually correct?**
  _`MemoryService` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `create_mcp()` (e.g. with `actor()` and `AccessRules`) actually correct?**
  _`create_mcp()` has 4 INFERRED edges - model-reasoned connections that need verification._