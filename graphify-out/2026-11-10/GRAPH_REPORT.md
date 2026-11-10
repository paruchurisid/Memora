# Graph Report - Memora  (2026-11-10)

## Corpus Check
- 111 files · ~71,356 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .css 4, .jsonl 2)

## Summary
- 1121 nodes · 2362 edges · 75 communities (56 shown, 19 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 226 edges (avg confidence: 0.9)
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
- os
- Memora buildout plan
- Neon
- api.py
- app.js
- create_mcp
- vercel_app.py
- shared-context-prototype/server.py
- remote.py
- test_ktp_wiki.py
- cli.py
- shared-app.js
- frontend.test.cjs
- AccessRules
- shared_workspace.test.cjs
- os
- ktp_workspace.test.cjs
- package.json
- Neon storage
- workspace_result
- console.py
- ktp.js
- protocol.py
- Lakebase Postgres
- Claimable Neon
- env
- Architecture
- Shared chats. Connected context.
- SlackNotes
- Implementation progress
- Access and identity
- Connecting agents
- Changelog
- Maintaining these docs
- Deploy the documentation separately
- Start the shared workspace
- Memory, conflicts, and time
- Testing and releases
- auth.py
- deploy
- Retrieval and evaluation
- pull_request_template.md
- steps
- test_console.py
- jobs
- lifespan
- HTTP example (PowerShell)
- AGENTS.md
- slack-bot.md
- RUNNING.md
- vercel.json
- memora-mcp
- ci.yml
- Handler
- create_server
- Operations runbook
- connect_neon.py
- env
- Benchmarks
- team_app

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 88 edges
2. `MemoryError` - 84 edges
3. `MemoryService` - 61 edges
4. `create_mcp()` - 43 edges
5. `SharedContext` - 34 edges
6. `StoreInput` - 32 edges
7. `IdentityRegistry` - 29 edges
8. `utcnow()` - 27 edges
9. `PerspectiveInput` - 26 edges
10. `StrictModel` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py
- `test_evaluation_runs_are_persisted_and_scoped()` --uses--> `Benchmarks`  [INFERRED]
  tests/test_buildout.py → src/memora/benchmarks.py

## Import Cycles
- None detected.

## Communities (75 total, 19 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.08
Nodes (16): IdentityRegistry, MemoryError, User, utcnow(), MemoryService, mutate(), mutate(), mutate() (+8 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.10
Nodes (18): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+10 more)

### Community 2 - "StoreInput"
Cohesion: 0.16
Nodes (21): PerspectiveInput, StoreInput, test_postgres_concurrency_and_idempotency(), shared(), test_archive_timestamps_read_only_and_restart(), test_claimed_identity_cannot_spoof_creator(), test_conflict_resolution_versioning_history_and_reopening(), test_corrupt_json_fails_closed_without_overwrite() (+13 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (10): create_app(), identity(), ktp_ask(), ktp_review(), ktp_stage(), memory_graph_propose(), memory_propose(), shared_context_member() (+2 more)

### Community 4 - "SharedContext"
Cohesion: 0.07
Nodes (17): PostgresSharedContext, SharedContext, auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), load() (+9 more)

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.18
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 6 - "os"
Cohesion: 0.10
Nodes (11): data(), demo(), data(), demo(), backlog(), fence(), generate(), write() (+3 more)

### Community 7 - "Memora buildout plan"
Cohesion: 0.06
Nodes (31): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+23 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - "api.py"
Cohesion: 0.16
Nodes (22): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, ClaimOperation, CommitGraphInput, LifecycleInput (+14 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "create_mcp"
Cohesion: 0.15
Nodes (24): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+16 more)

### Community 12 - "vercel_app.py"
Cohesion: 0.10
Nodes (6): PostgresDocument, PostgresIdentities, PostgresWiki, create_runtime_app(), create_vercel_app(), lifespan()

### Community 13 - "shared-context-prototype/server.py"
Cohesion: 0.26
Nodes (7): do_chat(), format_shared(), llm(), log_event(), run_inference(), run_summarizer(), snapshot()

### Community 14 - "remote.py"
Cohesion: 0.14
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 15 - "test_ktp_wiki.py"
Cohesion: 0.07
Nodes (24): digest(), KtpWiki, relevance(), terms(), anyio_backend(), disable_background_wiki_network(), identities(), service() (+16 more)

### Community 16 - "cli.py"
Cohesion: 0.14
Nodes (12): migrate(), main(), export_backup(), import_backup(), PostgresStorage, create_storage(), SemanticSearch, JsonStorage (+4 more)

### Community 17 - "shared-app.js"
Cohesion: 0.16
Nodes (25): Provision services with neon config, accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames (+17 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.16
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 20 - "AccessRules"
Cohesion: 0.23
Nodes (11): AccessRules, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_agent_management_persists_and_revokes_existing_identity(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl(), test_idempotency_is_atomic_scoped_and_rejects_changed_payload(), test_product_contract_query_diff_commit_and_forget() (+3 more)

### Community 21 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 22 - "os"
Cohesion: 0.22
Nodes (3): main(), request(), atomic_json()

### Community 23 - "ktp_workspace.test.cjs"
Cohesion: 0.17
Nodes (8): assert, copy(), fs, html, { JSDOM }, script, { test }, workspace()

### Community 24 - "package.json"
Cohesion: 0.14
Nodes (16): dependencies, @neon/config@^1.3.2, @neon/env@^1.2.3, devDependencies, jsdom@26.1.0, prettier@3.6.2, name, private (+8 more)

### Community 25 - "Neon storage"
Cohesion: 0.29
Nodes (5): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 28 - "ktp.js"
Cohesion: 0.38
Nodes (10): addMessage(), ask(), esc(), load(), mutate(), notice(), renderStatus(), renderSuggestions() (+2 more)

### Community 30 - "Lakebase Postgres"
Cohesion: 0.05
Nodes (29): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Autoscaling, Branching, Choose CLI or MCP, Connection Pooling (+21 more)

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "env"
Cohesion: 0.17
Nodes (13): MEMORA_TEST_ADMIN_URL, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, postgres, env, image, options (+5 more)

### Community 34 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "SlackNotes"
Cohesion: 0.12
Nodes (19): main(), phase(), clean_text(), main(), run(), flush(), receive(), SlackNotes (+11 more)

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

### Community 46 - "auth.py"
Cohesion: 0.13
Nodes (6): evaluate(), score(), Config, test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 47 - "deploy"
Cohesion: 0.17
Nodes (12): cancel-in-progress, group, concurrency, environment, if, name, needs, runs-on (+4 more)

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 54 - "steps"
Cohesion: 0.23
Nodes (12): steps, steps, id, name, run, shell, uses, with (+4 more)

### Community 55 - "test_console.py"
Cohesion: 0.29
Nodes (8): call(), console(), headers(), test_bridge_cannot_spoof_user_or_promote_viewer(), test_conflict_roundtrip_uses_same_memory_as_rest(), test_errors_are_visible_mcp_envelopes(), test_identity_does_not_disclose_token_or_other_users(), test_sdk_discovery_and_response_envelope()

### Community 56 - "jobs"
Cohesion: 0.22
Nodes (9): runs-on, jobs, frontend, test, os, python, matrix, runs-on (+1 more)

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

### Community 64 - "vercel.json"
Cohesion: 0.22
Nodes (8): excludeFiles, maxDuration, framework, functions, app.py, git, deploymentEnabled, $schema

### Community 66 - "ci.yml"
Cohesion: 0.25
Nodes (7): name, on, pull_request, push, workflow_dispatch, permissions, contents

### Community 68 - "create_server"
Cohesion: 0.38
Nodes (5): create_server(), authenticated(), end_headers(), __init__(), send_head()

### Community 69 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 71 - "connect_neon.py"
Cohesion: 0.47
Nodes (3): connection_urls(), inspect(), main()

### Community 72 - "env"
Cohesion: 0.50
Nodes (4): env, VERCEL_ORG_ID, VERCEL_PROJECT_ID, VERCEL_TOKEN

## Knowledge Gaps
- **1 isolated node(s):** `memora-mcp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 426 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Memora` connect `Memora buildout plan` to `frontend.test.cjs`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.330) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `test_api_admin_review_and_embed_policy()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `memora-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.08022333235380547 - nodes in this community are weakly interconnected._
- **Why does `HTTP example (PowerShell)` connect `HTTP example (PowerShell)` to `Memora buildout plan`?**
  _High betweenness centrality (0.300) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `RegistryVerifier`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `Lakebase Postgres` be split into smaller, more focused modules?**
  _Cohesion score 0.09956709956709957 - nodes in this community are weakly interconnected._