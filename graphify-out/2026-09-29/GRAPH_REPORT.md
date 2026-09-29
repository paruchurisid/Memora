# Graph Report - Memora  (2026-09-29)

## Corpus Check
- 100 files · ~65,586 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .css 3, .jsonl 2)

## Summary
- 879 nodes · 1770 edges · 54 communities (43 shown, 11 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 173 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4d7d09db`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- api.py
- MemoryError
- create_app
- StoreInput
- Lakebase Postgres
- app.js
- frontend.test.cjs
- remote.py
- Neon
- Memora buildout plan
- service.py
- test_console.py
- What You Must Do When Invoked
- buildout_demo.py
- cli.py
- IdentityRegistry
- auth.py
- scripts/shared-context-prototype/server.py
- shared-context-prototype/server.py
- deploy/server.py
- shared-app.js
- test_docs.py
- evaluation.py
- graphify reference: extra exports and benchmark
- SharedContext
- Claimable Neon
- Architecture
- Shared memory. Documented decisions.
- Neon storage
- Operations runbook
- Access and identity
- connect_neon.py
- Connecting agents
- Changelog
- Maintaining these docs
- Deploy the documentation separately
- Memory, conflicts, and time
- Testing and releases
- Quick start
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
1. `create_app()` - 87 edges
2. `MemoryError` - 67 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 46 edges
5. `StoreInput` - 33 edges
6. `IdentityRegistry` - 30 edges
7. `utcnow()` - 27 edges
8. `PerspectiveInput` - 27 edges
9. `StrictModel` - 26 edges
10. `actor()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py
- `test_evaluation_runs_are_persisted_and_scoped()` --uses--> `Benchmarks`  [INFERRED]
  tests/test_buildout.py → src/memora/benchmarks.py

## Import Cycles
- None detected.

## Communities (54 total, 11 thin omitted)

### Community 0 - "api.py"
Cohesion: 0.06
Nodes (52): ConsoleBridge, ToolCall, create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive() (+44 more)

### Community 1 - "MemoryError"
Cohesion: 0.09
Nodes (15): MemoryError, utcnow(), SemanticSearch, MemoryService, mutate(), mutate(), mutate(), read() (+7 more)

### Community 2 - "create_app"
Cohesion: 0.04
Nodes (5): create_app(), identity(), memory_graph_propose(), shared_context_chat(), shared_context_toggle()

### Community 3 - "StoreInput"
Cohesion: 0.09
Nodes (33): memory_propose(), AccessRules, PerspectiveInput, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl() (+25 more)

### Community 4 - "Lakebase Postgres"
Cohesion: 0.05
Nodes (42): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+34 more)

### Community 5 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 6 - "frontend.test.cjs"
Cohesion: 0.06
Nodes (29): dependencies, @neon/config, @neon/env, devDependencies, jsdom, prettier, name, private (+21 more)

### Community 7 - "remote.py"
Cohesion: 0.07
Nodes (7): Choose CLI or MCP, check(), Links, main(), MCPPathOnly, RegistryVerifier, remote_app()

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - "Memora buildout plan"
Cohesion: 0.07
Nodes (27): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+19 more)

### Community 10 - "service.py"
Cohesion: 0.12
Nodes (3): main(), request(), postgres()

### Community 11 - "test_console.py"
Cohesion: 0.10
Nodes (18): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal, auth(), client(), test_http_lifecycle_and_identity_binding() (+10 more)

### Community 12 - "What You Must Do When Invoked"
Cohesion: 0.08
Nodes (24): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Part A - Structural extraction for code files (+16 more)

### Community 13 - "buildout_demo.py"
Cohesion: 0.13
Nodes (7): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory(), test_authenticated_remote_mcp_and_revocation()

### Community 14 - "cli.py"
Cohesion: 0.25
Nodes (10): migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), JsonStorage, StorageError (+2 more)

### Community 16 - "auth.py"
Cohesion: 0.16
Nodes (4): backlog(), fence(), generate(), write()

### Community 17 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 18 - "shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 19 - "deploy/server.py"
Cohesion: 0.12
Nodes (5): create_server(), authenticated(), end_headers(), __init__(), send_head()

### Community 20 - "shared-app.js"
Cohesion: 0.25
Nodes (12): drawMemoryGraph(), paint(), select(), escape(), positions, api(), esc(), ids (+4 more)

### Community 21 - "test_docs.py"
Cohesion: 0.22
Nodes (7): anyio_backend(), identities(), service(), load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 22 - "evaluation.py"
Cohesion: 0.31
Nodes (5): evaluate(), score(), test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 23 - "graphify reference: extra exports and benchmark"
Cohesion: 0.22
Nodes (8): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7a - FalkorDB export (only if --falkordb or --falkordb-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 25 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 26 - "Architecture"
Cohesion: 0.29
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 27 - "Shared memory. Documented decisions."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared memory. Documented decisions., Ship these docs separately, Understand the code

### Community 28 - "Neon storage"
Cohesion: 0.29
Nodes (5): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected

### Community 29 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 30 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 31 - "connect_neon.py"
Cohesion: 0.47
Nodes (3): connection_urls(), inspect(), main()

### Community 32 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 33 - "Changelog"
Cohesion: 0.33
Nodes (5): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, Changelog, Initial MVP

### Community 34 - "Maintaining these docs"
Cohesion: 0.33
Nodes (6): Backlog states, Build safety, Changelog entry, Local refresh, Maintaining these docs, Sources of truth

### Community 35 - "Deploy the documentation separately"
Cohesion: 0.33
Nodes (6): Build the artifact, Container, Deploy the documentation separately, Ongoing updates, Other hosts, Protected standalone server

### Community 36 - "Memory, conflicts, and time"
Cohesion: 0.33
Nodes (5): Event lifecycle, Memory, conflicts, and time, Perspective and arbitration, Sources and evidence, Time and revision history

### Community 37 - "Testing and releases"
Cohesion: 0.40
Nodes (4): Change workflow, Local checks, Release independence, Testing and releases

### Community 38 - "Quick start"
Cohesion: 0.40
Nodes (5): Existing configured workspace, Fresh checkout, Prepare semantic retrieval, Quick start, Run the documentation platform

### Community 39 - "graphify reference: add a URL and watch a folder"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 40 - "graphify reference: commit hook and native CLAUDE.md integration"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 41 - "graphify reference: incremental update and cluster-only"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

### Community 43 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 44 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 48 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

## Knowledge Gaps
- **203 isolated node(s):** `name`, `private`, `test`, `format`, `check` (+198 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 370 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MemoryService` connect `MemoryError` to `api.py`, `StoreInput`, `service.py`, `cli.py`, `IdentityRegistry`, `auth.py`, `test_docs.py`, `evaluation.py`?**
  _High betweenness centrality (0.142) - this node is a cross-community bridge._
- **Why does `create_app()` connect `create_app` to `api.py`, `MemoryError`, `StoreInput`, `remote.py`, `test_console.py`, `Benchmarks`, `cli.py`, `auth.py`, `HTTP example (PowerShell)`, `SharedContext`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Why does `HTTP example (PowerShell)` connect `HTTP example (PowerShell)` to `MemoryError`, `Memora buildout plan`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `ToolCall`) actually correct?**
  _`create_app()` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Are the 18 inferred relationships involving `MemoryService` (e.g. with `generate()` and `IdentityRegistry`) actually correct?**
  _`MemoryService` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `create_mcp()` (e.g. with `actor()` and `AccessRules`) actually correct?**
  _`create_mcp()` has 4 INFERRED edges - model-reasoned connections that need verification._