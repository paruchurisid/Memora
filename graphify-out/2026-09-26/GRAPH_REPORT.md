# Graph Report - Memora  (2026-09-26)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 935 nodes · 1861 edges · 58 communities (47 shown, 11 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 154 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c5b7b1bf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- api.py
- MemoryService
- scripts/shared-context-prototype/server.py
- MemoryError
- Lakebase Postgres
- test_console.py
- create_app
- app.js
- Memora buildout plan
- remote.py
- Neon
- buildout_demo.py
- What You Must Do When Invoked
- service.py
- SharedContext
- auth.py
- cli.py
- IdentityRegistry
- shared-app.js
- frontend.test.cjs
- shared_workspace.test.cjs
- workspace_result
- evaluation.py
- package.json
- setup_local_postgres.py
- graphify reference: extra exports and benchmark
- Claimable Neon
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
- SemanticSearch
- graphify reference: add a URL and watch a folder
- graphify reference: commit hook and native CLAUDE.md integration
- graphify reference: incremental update and cluster-only
- Retrieval and evaluation
- pull_request_template.md
- scripts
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
8. `utcnow()` - 27 edges
9. `StrictModel` - 26 edges
10. `SharedContext` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `test_legacy_data_migrates_without_exposing_private_history()` --uses--> `SharedContext`  [INFERRED]
  tests/test_shared_context.py → src/memora/shared_context.py
- `test_same_chat_cannot_overlap_replies()` --uses--> `SharedContext`  [INFERRED]
  tests/test_shared_context.py → src/memora/shared_context.py
- `Perspectives and time` --references--> `memory()`  [INFERRED]
  README.md → tests/frontend.test.cjs

## Import Cycles
- None detected.

## Communities (58 total, 11 thin omitted)

### Community 0 - "api.py"
Cohesion: 0.06
Nodes (67): BaseModel, fastapi, fastapi_responses, fastapi_security, fastapi_staticfiles, FastMCP, mcp_server_fastmcp, mcp_server_fastmcp_exceptions (+59 more)

### Community 1 - "MemoryService"
Cohesion: 0.10
Nodes (14): utcnow(), MemoryService, mutate(), mutate(), mutate(), read(), mutate(), read() (+6 more)

### Community 2 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.06
Nodes (36): base64, bcrypt, binascii, create_server(), authenticated(), end_headers(), send_head(), Standalone, authenticated server for a prebuilt documentation artifact. (+28 more)

### Community 3 - "MemoryError"
Cohesion: 0.09
Nodes (37): Exception, field_validator, MemoryError, Benchmarks, AccessRules, PerspectiveInput, StoreInput, shared() (+29 more)

### Community 4 - "Lakebase Postgres"
Cohesion: 0.04
Nodes (43): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+35 more)

### Community 5 - "test_console.py"
Cohesion: 0.06
Nodes (37): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal, concurrent_futures, fastapi_testclient, importlib_util (+29 more)

### Community 6 - "create_app"
Cohesion: 0.04
Nodes (5): create_app(), identity(), memory_graph_propose(), memory_propose(), shared_context_member()

### Community 7 - "app.js"
Cohesion: 0.10
Nodes (37): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+29 more)

### Community 8 - "Memora buildout plan"
Cohesion: 0.06
Nodes (30): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+22 more)

### Community 9 - "remote.py"
Cohesion: 0.07
Nodes (22): html_parser, HTMLParser, mcp_server_auth_middleware_auth_context, mcp_server_auth_middleware_bearer_auth, mcp_server_auth_provider, mcp_server_transport_security, re, check() (+14 more)

### Community 10 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 11 - "buildout_demo.py"
Cohesion: 0.12
Nodes (19): argparse, asyncio, Regenerate reference content on every build and development reload., data(), demo(), Exercise two real stdio clients, then arbitrate through the console HTTP bridge., data(), demo() (+11 more)

### Community 12 - "What You Must Do When Invoked"
Cohesion: 0.08
Nodes (24): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Part A - Structural extraction for code files (+16 more)

### Community 13 - "service.py"
Cohesion: 0.17
Nodes (17): contextlib, copy, datetime, json, os, psycopg, psycopg_conninfo, psycopg_types_json (+9 more)

### Community 14 - "SharedContext"
Cohesion: 0.16
Nodes (3): Create a chat owned by this browser, retaining its other chats., Yield text deltas, then commit one exchange and any opt-in note., SharedContext

### Community 15 - "auth.py"
Cohesion: 0.16
Nodes (17): ast, collections, filelock, hashlib, memora, pathlib, backlog(), fence() (+9 more)

### Community 16 - "cli.py"
Cohesion: 0.25
Nodes (12): RuntimeError, migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), JsonStorage (+4 more)

### Community 17 - "IdentityRegistry"
Cohesion: 0.17
Nodes (3): IdentityRegistry, Path, User

### Community 18 - "shared-app.js"
Cohesion: 0.20
Nodes (20): accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames, inspectNode() (+12 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.15
Nodes (16): Perspectives and time, ref_node_assert, ref_node_fs, ref_node_test, assert, fs, html, { JSDOM } (+8 more)

### Community 20 - "shared_workspace.test.cjs"
Cohesion: 0.13
Nodes (12): ref_node_child_process, assert, copy(), fixture, fs, generated, html, { JSDOM } (+4 more)

### Community 21 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 22 - "evaluation.py"
Cohesion: 0.31
Nodes (8): importlib_resources, evaluate(), Evaluation uses independently labeled relevance and visibility, not the ACL…, score(), test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect(), time

### Community 23 - "package.json"
Cohesion: 0.18
Nodes (9): devDependencies, jsdom, prettier, name, private, jsdom, @neon/config, @neon/env (+1 more)

### Community 24 - "setup_local_postgres.py"
Cohesion: 0.20
Nodes (8): main(), Create two scoped OpenAI demo service-account keys and cap project spend. This…, request(), Prepare a loopback-only portable PostgreSQL on Windows without a system service., secrets, socket, urllib_error, urllib_request

### Community 25 - "graphify reference: extra exports and benchmark"
Cohesion: 0.22
Nodes (8): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7a - FalkorDB export (only if --falkordb or --falkordb-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 26 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 27 - "Architecture"
Cohesion: 0.29
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 28 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 29 - "Neon storage"
Cohesion: 0.29
Nodes (5): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected

### Community 30 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 31 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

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

### Community 36 - "Start the shared workspace"
Cohesion: 0.33
Nodes (6): Developer interfaces, Existing configured workspace, Fresh checkout, Prepare semantic retrieval, Run the documentation platform, Start the shared workspace

### Community 37 - "Memory, conflicts, and time"
Cohesion: 0.33
Nodes (5): Event lifecycle, Memory, conflicts, and time, Perspective and arbitration, Sources and evidence, Time and revision history

### Community 38 - "Testing and releases"
Cohesion: 0.40
Nodes (4): Change workflow, Local checks, Release independence, Testing and releases

### Community 40 - "graphify reference: add a URL and watch a folder"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 41 - "graphify reference: commit hook and native CLAUDE.md integration"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 42 - "graphify reference: incremental update and cluster-only"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

### Community 44 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 45 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 46 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, check, format, test

### Community 49 - "dependencies"
Cohesion: 0.67
Nodes (3): dependencies, @neon/config, @neon/env

### Community 50 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

## Knowledge Gaps
- **217 isolated node(s):** `Architecture: How to Use Neon`, `Branch configuration`, `Fetching Docs as Markdown`, `Finding the Right Page`, `Function env and `neon deploy`` (+212 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 385 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MemoryService` connect `MemoryService` to `api.py`, `MemoryError`, `test_console.py`, `SemanticSearch`, `service.py`, `auth.py`, `cli.py`, `IdentityRegistry`, `evaluation.py`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Why does `create_app()` connect `create_app` to `api.py`, `MemoryError`, `test_console.py`, `remote.py`, `SharedContext`, `auth.py`, `cli.py`, `HTTP example (PowerShell)`, `workspace_result`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Why does `Memora` connect `Memora buildout plan` to `HTTP example (PowerShell)`, `frontend.test.cjs`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Are the 18 inferred relationships involving `MemoryService` (e.g. with `generate()` and `IdentityRegistry`) actually correct?**
  _`MemoryService` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `create_mcp()` (e.g. with `generate()` and `actor()`) actually correct?**
  _`create_mcp()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 19 inferred relationships involving `StoreInput` (e.g. with `MemoryService` and `shared()`) actually correct?**
  _`StoreInput` has 19 INFERRED edges - model-reasoned connections that need verification._