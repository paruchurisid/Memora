# Graph Report - Memora  (2026-11-04)

## Corpus Check
- 101 files · ~71,411 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 3, .css 3, .jsonl 2)

## Summary
- 1118 nodes · 2407 edges · 64 communities (57 shown, 7 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 298 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d41b1970`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MemoryError
- Lakebase Postgres
- Benchmarks
- create_app
- SharedContext
- scripts/shared-context-prototype/server.py
- team_app
- Memora buildout plan
- Neon
- api.py
- app.js
- Semantic Vector Search
- json
- create_mcp
- test_console.py
- Implementation progress
- shared-app.js
- env
- frontend.test.cjs
- progress.md
- Architecture
- package.json
- shared-context-prototype/server.py
- owned_participant
- shared_workspace.test.cjs
- library.js
- conversation_library.test.cjs
- Claimable Neon
- Shared chats. Connected context.
- Operations runbook
- with
- Access and identity
- Connecting agents
- Changelog
- Maintaining these docs
- Deploy the documentation separately
- Start the shared workspace
- Memory, conflicts, and time
- postgres
- documentation
- mkdocs.yml
- MemoryError
- Memora
- Retrieval and evaluation
- pull_request_template.md
- check_docs.py
- hybrid-search.md
- links
- palette
- HTTP example (PowerShell)
- AGENTS.md
- theme
- RUNNING.md
- Full-Text Search with BM25 Ranking
- memora-mcp
- Setup Flow
- Troubleshooting and Neon-Specific Performance
- nav
- Operate and maintain
- Understand the code
- Start here
- markdown_extensions

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 89 edges
2. `MemoryError` - 79 edges
3. `MemoryService` - 67 edges
4. `create_mcp()` - 46 edges
5. `SharedContext` - 44 edges
6. `StoreInput` - 33 edges
7. `IdentityRegistry` - 30 edges
8. `PerspectiveInput` - 27 edges
9. `utcnow()` - 27 edges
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

## Communities (64 total, 7 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.08
Nodes (16): IdentityRegistry, User, utcnow(), MemoryService, mutate(), mutate(), mutate(), read() (+8 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.15
Nodes (13): Autoscaling, Branching, Connection Pooling, Gotchas, Instant Restore, IP Allow Lists, Lakebase Postgres, Lakebase Search (+5 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (4): create_app(), memory_propose(), test_rotated_console_token_rebinds_cached_sdk_server(), test_added_chats_and_sessions_survive_restart()

### Community 4 - "SharedContext"
Cohesion: 0.07
Nodes (17): archive(), text_field(), SharedContext, test_ai_summary_uses_only_archive_and_falls_back(), test_import_validation_snapshot_persistence_and_metadata(), test_nested_folders_rename_move_privacy_and_cycle_prevention(), test_organization_choices_are_permission_filtered_canonical_and_search_independent(), test_private_archives_search_sharing_and_revocation() (+9 more)

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.17
Nodes (9): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+1 more)

### Community 7 - "Memora buildout plan"
Cohesion: 0.13
Nodes (13): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+5 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - "api.py"
Cohesion: 0.05
Nodes (65): ToolCall, evaluate(), score(), AccessInput, AccessRules, AgentCreate, AgentUpdate, ArchiveInput (+57 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (37): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+29 more)

### Community 11 - "Semantic Vector Search"
Cohesion: 0.22
Nodes (9): Build the Index, Contents, Create the Extension, Prepare Embeddings, Query, Semantic Vector Search, Tune Search, Tune the Index (+1 more)

### Community 13 - "json"
Cohesion: 0.05
Nodes (34): on_page_markdown(), on_pre_build(), data(), demo(), data(), demo(), main(), request() (+26 more)

### Community 14 - "create_mcp"
Cohesion: 0.06
Nodes (30): ConsoleBridge, create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts() (+22 more)

### Community 15 - "test_console.py"
Cohesion: 0.14
Nodes (13): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), call(), console(), headers() (+5 more)

### Community 16 - "Implementation progress"
Cohesion: 0.15
Nodes (13): Conversation library (2026-10-08), Implementation progress, Product contract slice, Remaining limitations, Share-note switch and isolation (2026-09-26), Shared conversation collections (2026-10-22), Shared graph readability pass, Shared workspace rebuild (2026-09-26) (+5 more)

### Community 17 - "shared-app.js"
Cohesion: 0.16
Nodes (25): Provision services with neon config, accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames (+17 more)

### Community 18 - "env"
Cohesion: 0.07
Nodes (32): MEMORA_TEST_ADMIN_URL, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, runs-on, steps, jobs, frontend (+24 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.15
Nodes (13): Perspectives and time, assert, fs, html, { JSDOM }, memory(), ok(), script (+5 more)

### Community 20 - "progress.md"
Cohesion: 0.50
Nodes (4): Change workflow, Local checks, Release independence, Testing and releases

### Community 22 - "Architecture"
Cohesion: 0.33
Nodes (6): Architecture, Deployment surfaces, Request path, Responsibility boundaries, Storage semantics, Trust boundaries

### Community 24 - "package.json"
Cohesion: 0.14
Nodes (16): dependencies, @neon/config@^1.3.2, @neon/env@^1.2.3, devDependencies, jsdom@26.1.0, prettier@3.6.2, name, private (+8 more)

### Community 25 - "shared-context-prototype/server.py"
Cohesion: 0.09
Nodes (14): create_server(), authenticated(), end_headers(), __init__(), send_head(), do_chat(), format_shared(), fresh_state() (+6 more)

### Community 26 - "owned_participant"
Cohesion: 0.25
Nodes (11): conversation_library_save(), owned_participant(), participant_name(), shared_context_chat(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 27 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 28 - "library.js"
Cohesion: 0.26
Nodes (24): applyNoteColors(), bindOrganizationPicker(), escapeLibrary(), folderPath(), libraryApi(), libraryCollections, libraryElement(), libraryFilters() (+16 more)

### Community 29 - "conversation_library.test.cjs"
Cohesion: 0.17
Nodes (7): assert, fs, html, { JSDOM }, record, script, { test }

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 35 - "Shared chats. Connected context."
Cohesion: 0.29
Nodes (7): Build next, Current implementation, Find your starting point, Integrate an agent, Shared chats. Connected context., Ship these docs separately, Understand the code

### Community 36 - "Operations runbook"
Cohesion: 0.14
Nodes (12): Neon storage, Next work, Reusable setup helper, Separate credentials, What is connected, Back up, Common failures, Credential handling (+4 more)

### Community 37 - "with"
Cohesion: 0.10
Nodes (19): runs-on, steps, jobs, build, name, on, pull_request, push (+11 more)

### Community 38 - "Access and identity"
Cohesion: 0.29
Nodes (6): Access and identity, Authentication today, Contexts, Deployment boundary, Event roles, Indirect exposure

### Community 39 - "Connecting agents"
Cohesion: 0.33
Nodes (5): Connecting agents, Integration demo, Response interpretation, Stdio, Streamable HTTP

### Community 40 - "Changelog"
Cohesion: 0.20
Nodes (9): 2026-09-09 — Engineering documentation platform, 2026-09-09 — Memora 0.2, 2026-09-09 — Neon storage connection, 2026-10-08 — Conversation library, 2026-10-22 — Shared conversation collections, 2026-10-27 — User notes and reusable organization choices, 2026-11-04 — Standalone notes and nested project folders, Changelog (+1 more)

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

### Community 46 - "postgres"
Cohesion: 0.12
Nodes (16): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+8 more)

### Community 47 - "documentation"
Cohesion: 0.13
Nodes (14): context, dockerfile, file, build, cap_drop, ports, read_only, restart (+6 more)

### Community 48 - "mkdocs.yml"
Cohesion: 0.14
Nodes (13): docs_dir, exclude_docs, extra, extra_css, generator, hooks, plugins, site_description (+5 more)

### Community 49 - "MemoryError"
Cohesion: 0.15
Nodes (10): conversation_collection_change(), conversation_collection_create(), conversation_library_edit(), conversation_library_read(), conversation_note(), identity(), memory_graph_propose(), shared_context_chat_stream() (+2 more)

### Community 50 - "Memora"
Cohesion: 0.14
Nodes (14): Access rules, Connect an MCP client, Conversation library, Developer interfaces, Evaluation and tests, Integration APIs, Internal documentation platform, Memora (+6 more)

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 54 - "check_docs.py"
Cohesion: 0.21
Nodes (3): check(), Links, main()

### Community 55 - "hybrid-search.md"
Cohesion: 0.38
Nodes (3): Adapt the Hybrid Search, Hybrid Search, RRF Example

### Community 57 - "links"
Cohesion: 0.29
Nodes (7): anchors, not_found, unrecognized_links, omitted_files, validation, links, nav

### Community 58 - "palette"
Cohesion: 0.29
Nodes (7): accent, primary, scheme, toggle, palette, icon, name

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

### Community 61 - "theme"
Cohesion: 0.29
Nodes (7): theme, favicon, features, font, language, logo, name

### Community 64 - "Full-Text Search with BM25 Ranking"
Cohesion: 0.33
Nodes (6): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively

### Community 66 - "Setup Flow"
Cohesion: 0.33
Nodes (6): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Setup Flow, When to use pooled vs direct connections

### Community 67 - "Troubleshooting and Neon-Specific Performance"
Cohesion: 0.33
Nodes (6): Choose CLI or MCP, Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Troubleshooting and Neon-Specific Performance

### Community 68 - "nav"
Cohesion: 0.33
Nodes (6): Connecting agents, Data schemas, HTTP API, MCP tools, nav, Integration reference

### Community 69 - "Operate and maintain"
Cohesion: 0.33
Nodes (6): Operate and maintain, Deploy the docs separately, Maintaining these docs, Neon storage, Runbook, Testing and releases

### Community 70 - "Understand the code"
Cohesion: 0.33
Nodes (6): Understand the code, Access and identity, Architecture, Code map, Memory, conflicts, and time, Retrieval and evaluation

### Community 71 - "Start here"
Cohesion: 0.40
Nodes (5): Start here, Build tally, Changelog, Engineering home, Quick start

### Community 73 - "markdown_extensions"
Cohesion: 0.67
Nodes (3): markdown_extensions, toc, permalink

## Knowledge Gaps
- **1 isolated node(s):** `memora-mcp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 455 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Memora` connect `Memora` to `frontend.test.cjs`, `HTTP example (PowerShell)`, `Memora buildout plan`?**
  _High betweenness centrality (0.300) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `main()`) actually correct?**
  _`MemoryError` has 21 INFERRED edges - model-reasoned connections that need verification._
- **What connects `memora-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.08028919330289193 - nodes in this community are weakly interconnected._
- **Why does `HTTP example (PowerShell)` connect `HTTP example (PowerShell)` to `Memora`?**
  _High betweenness centrality (0.271) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `MemoryService` (e.g. with `generate()` and `IdentityRegistry`) actually correct?**
  _`MemoryService` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `create_app` be split into smaller, more focused modules?**
  _Cohesion score 0.0425531914893617 - nodes in this community are weakly interconnected._