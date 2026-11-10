# Graph Report - Memora  (2026-11-10)

## Corpus Check
- 114 files · ~72,694 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .css 4, .jsonl 2)

## Summary
- 1204 nodes · 2457 edges · 82 communities (64 shown, 18 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 222 edges (avg confidence: 0.9)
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
- Handler
- os
- Memora buildout plan
- Neon
- api.py
- app.js
- create_mcp
- KtpWiki
- scripts/shared-context-prototype/server.py
- remote.py
- test_ktp_wiki.py
- cli.py
- shared-app.js
- model_validator
- frontend.test.cjs
- test_agent_management_persists_and_revokes_existing_identity
- shared_workspace.test.cjs
- json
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
- generate_docs.py
- deploy
- Retrieval and evaluation
- pull_request_template.md
- steps
- pytest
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
- cloud_state.py
- mkdocs.yml
- steps
- links
- Operate and maintain
- palette
- theme
- nav
- Understand the code
- Start here
- markdown_extensions

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 89 edges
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
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py
- `Perspectives and time` --references--> `memory()`  [INFERRED]
  README.md → tests/frontend.test.cjs

## Import Cycles
- None detected.

## Communities (82 total, 18 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.08
Nodes (17): IdentityRegistry, MemoryError, User, utcnow(), SemanticSearch, MemoryService, mutate(), mutate() (+9 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.10
Nodes (18): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+10 more)

### Community 2 - "StoreInput"
Cohesion: 0.07
Nodes (37): Benchmarks, evaluate(), score(), AccessRules, PerspectiveInput, StoreInput, shared(), test_activity_shared_results_are_redacted_after_access_revocation() (+29 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (8): create_app(), identity(), ktp_ask(), ktp_review(), ktp_stage(), memory_graph_propose(), memory_propose(), shared_context_member()

### Community 4 - "SharedContext"
Cohesion: 0.12
Nodes (4): SharedContext, test_capture_only_shared_ktp_user_material_and_survives_restart(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_sharing_setting_is_captured_when_reply_starts()

### Community 5 - "Handler"
Cohesion: 0.31
Nodes (3): fresh_state(), Handler, snapshot()

### Community 6 - "os"
Cohesion: 0.12
Nodes (6): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory()

### Community 7 - "Memora buildout plan"
Cohesion: 0.05
Nodes (36): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+28 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - "api.py"
Cohesion: 0.17
Nodes (20): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, ClaimOperation, CommitGraphInput, LifecycleInput (+12 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "create_mcp"
Cohesion: 0.15
Nodes (24): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+16 more)

### Community 12 - "KtpWiki"
Cohesion: 0.11
Nodes (5): PostgresDocument, digest(), KtpWiki, relevance(), terms()

### Community 13 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.16
Nodes (13): do_chat(), format_shared(), llm(), log_event(), run_inference(), run_summarizer(), do_chat(), format_shared() (+5 more)

### Community 14 - "remote.py"
Cohesion: 0.15
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 15 - "test_ktp_wiki.py"
Cohesion: 0.13
Nodes (15): contribute(), install_index(), seed(), test_api_admin_review_and_embed_policy(), test_assistant_retrieves_only_deployed_content_and_uses_no_chat_history(), test_capture_failure_does_not_fail_chat_and_can_retry(), test_deduplicates_across_conversations_and_concurrent_reconciliation(), test_export_requires_approval_and_escapes_active_markdown() (+7 more)

### Community 16 - "cli.py"
Cohesion: 0.13
Nodes (15): connection_urls(), inspect(), main(), migrate(), main(), export_backup(), import_backup(), PostgresStorage (+7 more)

### Community 17 - "shared-app.js"
Cohesion: 0.16
Nodes (25): Provision services with neon config, accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames (+17 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.16
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 21 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 22 - "json"
Cohesion: 0.19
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
Cohesion: 0.18
Nodes (12): MEMORA_TEST_ADMIN_URL, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, postgres, env, image, options (+4 more)

### Community 34 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "SlackNotes"
Cohesion: 0.16
Nodes (17): clean_text(), main(), run(), flush(), receive(), SlackNotes, source_link(), terms() (+9 more)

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

### Community 46 - "generate_docs.py"
Cohesion: 0.12
Nodes (7): backlog(), fence(), generate(), write(), main(), phase(), test_authenticated_remote_mcp_and_revocation()

### Community 47 - "deploy"
Cohesion: 0.12
Nodes (16): cancel-in-progress, group, concurrency, env, environment, if, name, needs (+8 more)

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 54 - "steps"
Cohesion: 0.25
Nodes (11): runs-on, steps, frontend, steps, run, uses, with, steps (+3 more)

### Community 55 - "pytest"
Cohesion: 0.05
Nodes (33): create_vercel_app(), lifespan(), anyio_backend(), disable_background_wiki_network(), identities(), service(), auth(), client() (+25 more)

### Community 56 - "jobs"
Cohesion: 0.33
Nodes (6): test, os, python, matrix, runs-on, strategy

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

### Community 64 - "vercel.json"
Cohesion: 0.22
Nodes (8): excludeFiles, maxDuration, framework, functions, app.py, git, deploymentEnabled, $schema

### Community 66 - "ci.yml"
Cohesion: 0.22
Nodes (8): jobs, name, on, pull_request, push, workflow_dispatch, permissions, contents

### Community 68 - "create_server"
Cohesion: 0.38
Nodes (5): create_server(), authenticated(), end_headers(), __init__(), send_head()

### Community 69 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

### Community 70 - "cloud_state.py"
Cohesion: 0.19
Nodes (6): PostgresIdentities, PostgresSharedContext, PostgresWiki, Config, create_runtime_app(), test_identity_rotation_and_wiki_capture_survive_restart()

### Community 71 - "mkdocs.yml"
Cohesion: 0.14
Nodes (13): docs_dir, exclude_docs, extra, extra_css, generator, hooks, plugins, site_description (+5 more)

### Community 72 - "steps"
Cohesion: 0.25
Nodes (8): steps, DEPLOYMENT_URL, VERCEL_AUTOMATION_BYPASS_SECRET, env, id, if, name, shell

### Community 73 - "links"
Cohesion: 0.29
Nodes (7): anchors, not_found, unrecognized_links, omitted_files, validation, links, nav

### Community 75 - "Operate and maintain"
Cohesion: 0.29
Nodes (7): Operate and maintain, Deploy the application to Vercel, Deploy the docs separately, Maintaining these docs, Neon storage, Runbook, Testing and releases

### Community 76 - "palette"
Cohesion: 0.29
Nodes (7): accent, primary, scheme, toggle, palette, icon, name

### Community 77 - "theme"
Cohesion: 0.29
Nodes (7): theme, favicon, features, font, language, logo, name

### Community 78 - "nav"
Cohesion: 0.33
Nodes (6): Connecting agents, Data schemas, HTTP API, MCP tools, nav, Integration reference

### Community 79 - "Understand the code"
Cohesion: 0.33
Nodes (6): Understand the code, Access and identity, Architecture, Code map, Memory, conflicts, and time, Retrieval and evaluation

### Community 80 - "Start here"
Cohesion: 0.40
Nodes (5): Start here, Build tally, Changelog, Engineering home, Quick start

### Community 81 - "markdown_extensions"
Cohesion: 0.67
Nodes (3): markdown_extensions, toc, permalink

## Knowledge Gaps
- **1 isolated node(s):** `memora-mcp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 483 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Memora` connect `Memora buildout plan` to `frontend.test.cjs`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.255) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `test_api_admin_review_and_embed_policy()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `memora-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.07974756167527251 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `MemoryError`, `StoreInput`, `SharedContext`, `cloud_state.py`, `console.py`, `api.py`, `KtpWiki`, `generate_docs.py`, `remote.py`, `cli.py`, `test_ktp_wiki.py`, `pytest`, `lifespan`, `workspace_result`, `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.239) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `RegistryVerifier`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `Lakebase Postgres` be split into smaller, more focused modules?**
  _Cohesion score 0.09956709956709957 - nodes in this community are weakly interconnected._