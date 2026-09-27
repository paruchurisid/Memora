# Graph Report - Memora  (2026-09-26)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 940 nodes · 1868 edges · 67 communities (54 shown, 13 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 159 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c5b7b1bf`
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
- test_console.py
- service.py
- buildout_demo.py
- What You Must Do When Invoked
- create_mcp
- cli.py
- shared-app.js
- IdentityRegistry
- frontend.test.cjs
- remote.py
- shared_workspace.test.cjs
- setupBuildout
- shared_context.py
- evaluation.py
- pytest
- workspace_result
- console.py
- package.json
- graphify reference: extra exports and benchmark
- protocol.py
- test_postgres.py
- Claimable Neon
- connect_neon.py
- Architecture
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
- Testing and releases
- ProposalCreateInput
- SemanticSearch
- graphify reference: add a URL and watch a folder
- graphify reference: commit hook and native CLAUDE.md integration
- graphify reference: incremental update and cluster-only
- Retrieval and evaluation
- pull_request_template.md
- scripts
- Benchmarks
- graphify reference: GitHub clone and cross-repo merge
- graphify reference: transcribe video and audio
- dependencies
- HTTP example (PowerShell)
- AGENTS.md
- extraction-spec.md
- RUNNING.md
- fixture
- memora-mcp
- fixture

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 75 edges
2. `MemoryError` - 73 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 46 edges
5. `StoreInput` - 32 edges
6. `IdentityRegistry` - 30 edges
7. `PerspectiveInput` - 27 edges
8. `SharedContext` - 27 edges
9. `utcnow()` - 27 edges
10. `StrictModel` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `test_evaluation_runs_are_persisted_and_scoped()` --uses--> `Benchmarks`  [INFERRED]
  tests/test_buildout.py → src/memora/benchmarks.py
- `Step 0 — Constrained query expansion (REQUIRED before traversal)` --references--> `auth()`  [INFERRED]
  .codex/skills/graphify/references/query.md → tests/test_api.py
- `Perspectives and time` --references--> `memory()`  [INFERRED]
  README.md → tests/frontend.test.cjs

## Import Cycles
- None detected.

## Communities (67 total, 13 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.11
Nodes (16): Exception, MemoryError, utcnow(), MemoryService, mutate(), mutate(), mutate(), read() (+8 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.05
Nodes (42): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+34 more)

### Community 2 - "StoreInput"
Cohesion: 0.09
Nodes (34): field_validator, memory_propose(), AccessRules, PerspectiveInput, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_evaluation_runs_are_persisted_and_scoped() (+26 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (4): create_app(), identity(), memory_graph_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.09
Nodes (12): concurrent_futures, parametrize, Create a chat owned by this browser, retaining its other chats., Yield text deltas, then commit one exchange and any opt-in note., SharedContext, team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats() (+4 more)

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.11
Nodes (24): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), BaseHTTPRequestHandler, run_inference() (+16 more)

### Community 6 - "deploy/server.py"
Cohesion: 0.07
Nodes (24): Choose CLI or MCP, base64, bcrypt, binascii, create_server(), authenticated(), end_headers(), send_head() (+16 more)

### Community 7 - "Memora buildout plan"
Cohesion: 0.06
Nodes (30): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+22 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - "api.py"
Cohesion: 0.16
Nodes (28): BaseModel, fastapi, fastapi_responses, fastapi_security, fastapi_staticfiles, AccessInput, AgentCreate, AgentUpdate (+20 more)

### Community 10 - "app.js"
Cohesion: 0.18
Nodes (27): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+19 more)

### Community 11 - "test_console.py"
Cohesion: 0.11
Nodes (21): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal, fastapi_testclient, auth(), client() (+13 more)

### Community 12 - "service.py"
Cohesion: 0.15
Nodes (17): ast, collections, Regenerate reference content on every build and development reload., filelock, hashlib, json, memora, pathlib (+9 more)

### Community 13 - "buildout_demo.py"
Cohesion: 0.13
Nodes (21): asyncio, contextlib, data(), demo(), Exercise two real stdio clients, then arbitrate through the console HTTP bridge., data(), demo(), Path (+13 more)

### Community 14 - "What You Must Do When Invoked"
Cohesion: 0.08
Nodes (24): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Part A - Structural extraction for code files (+16 more)

### Community 15 - "create_mcp"
Cohesion: 0.15
Nodes (25): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+17 more)

### Community 16 - "cli.py"
Cohesion: 0.23
Nodes (13): psycopg_types_json, RuntimeError, migrate(), main(), export_backup(), import_backup(), PostgresStorage, PostgreSQL transaction adapter; normalized collections with JSONB event… (+5 more)

### Community 17 - "shared-app.js"
Cohesion: 0.19
Nodes (21): accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames, inspectNode() (+13 more)

### Community 18 - "IdentityRegistry"
Cohesion: 0.17
Nodes (3): IdentityRegistry, Path, User

### Community 19 - "frontend.test.cjs"
Cohesion: 0.15
Nodes (16): Perspectives and time, ref_node_assert, ref_node_fs, ref_node_test, assert, fs, html, { JSDOM } (+8 more)

### Community 20 - "remote.py"
Cohesion: 0.14
Nodes (11): mcp_server_auth_middleware_auth_context, mcp_server_auth_middleware_bearer_auth, mcp_server_auth_provider, mcp_server_transport_security, MCPPathOnly, Streamable HTTP MCP with per-request static bearer authentication., Keep the root mount from challenging unrelated, nonexistent routes., RegistryVerifier (+3 more)

### Community 21 - "shared_workspace.test.cjs"
Cohesion: 0.13
Nodes (12): ref_node_child_process, assert, copy(), fixture, fs, generated, html, { JSDOM } (+4 more)

### Community 22 - "setupBuildout"
Cohesion: 0.22
Nodes (10): setupBuildout(), connected(), openAgent(), refreshActivity(), refreshAgents(), refreshRuns(), renderCall(), scoped() (+2 more)

### Community 23 - "shared_context.py"
Cohesion: 0.20
Nodes (10): copy, os, main(), Create two scoped OpenAI demo service-account keys and cap project spend. This…, request(), Prepare a loopback-only portable PostgreSQL on Windows without a system service., secrets, Shared-context orchestration for the browser console. Provider credentials are… (+2 more)

### Community 24 - "evaluation.py"
Cohesion: 0.29
Nodes (9): importlib_resources, evaluate(), Evaluation uses independently labeled relevance and visibility, not the ACL…, score(), Config, test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect() (+1 more)

### Community 25 - "pytest"
Cohesion: 0.24
Nodes (10): importlib_util, pytest, anyio_backend(), identities(), fixture, service(), load(), test_artifact_check_rejects_broken_links_and_credentials() (+2 more)

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 27 - "console.py"
Cohesion: 0.24
Nodes (6): mcp_server_fastmcp_exceptions, pydantic, ConsoleBridge, Authenticated browser bridge to the same SDK tools exposed over stdio., ToolCall, typing

### Community 28 - "package.json"
Cohesion: 0.18
Nodes (9): devDependencies, jsdom, prettier, name, private, jsdom, @neon/config, @neon/env (+1 more)

### Community 29 - "graphify reference: extra exports and benchmark"
Cohesion: 0.22
Nodes (8): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7a - FalkorDB export (only if --falkordb or --falkordb-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 30 - "protocol.py"
Cohesion: 0.29
Nodes (5): FastMCP, mcp_server_fastmcp, mcp_types, envelope(), TracedMCP

### Community 31 - "test_postgres.py"
Cohesion: 0.25
Nodes (7): psycopg, psycopg_conninfo, postgres(), fixture, test_neon_cutover_preserves_other_tables_and_refuses_nonempty_target(), test_postgres_concurrency_and_idempotency(), uuid

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "connect_neon.py"
Cohesion: 0.38
Nodes (6): argparse, datetime, connection_urls(), inspect(), main(), Inspect or migrate the active Memora store to a supplied Neon database. The…

### Community 34 - "Architecture"
Cohesion: 0.29
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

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
Cohesion: 0.33
Nodes (5): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, Changelog, Initial MVP

### Community 41 - "Maintaining these docs"
Cohesion: 0.33
Nodes (6): Backlog states, Build safety, Changelog entry, Local refresh, Maintaining these docs, Sources of truth

### Community 42 - "Deploy the documentation separately"
Cohesion: 0.33
Nodes (6): Build the artifact, Container, Deploy the documentation separately, Ongoing updates, Other hosts, Protected standalone server

### Community 43 - "Start the shared workspace"
Cohesion: 0.33
Nodes (6): Developer interfaces, Existing configured workspace, Fresh checkout, Prepare semantic retrieval, Run the documentation platform, Start the shared workspace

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

### Community 54 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, check, format, test

### Community 58 - "dependencies"
Cohesion: 0.67
Nodes (3): dependencies, @neon/config, @neon/env

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

## Knowledge Gaps
- **218 isolated node(s):** `Prepare and Index Text`, `Query and Interpret Scores`, `Set Parameters at Build Time or Per Query`, `Set the Candidate Limit`, `Use Prefilter Selectively` (+213 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 388 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MemoryService` connect `MemoryError` to `StoreInput`, `api.py`, `service.py`, `SemanticSearch`, `cli.py`, `IdentityRegistry`, `evaluation.py`, `pytest`, `test_postgres.py`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Why does `create_app()` connect `create_app` to `MemoryError`, `StoreInput`, `SharedContext`, `console.py`, `api.py`, `test_console.py`, `service.py`, `cli.py`, `remote.py`, `Benchmarks`, `workspace_result`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.135) - this node is a cross-community bridge._
- **Why does `Memora` connect `Memora buildout plan` to `frontend.test.cjs`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `team_app()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Are the 18 inferred relationships involving `MemoryService` (e.g. with `generate()` and `IdentityRegistry`) actually correct?**
  _`MemoryService` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `create_mcp()` (e.g. with `generate()` and `actor()`) actually correct?**
  _`create_mcp()` has 5 INFERRED edges - model-reasoned connections that need verification._