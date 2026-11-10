# Graph Report - Memora  (2026-11-05)

## Corpus Check
- 103 files · ~68,168 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: .css 4, (none) 3, .jsonl 2)

## Summary
- 983 nodes · 2134 edges · 63 communities (50 shown, 13 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 222 edges (avg confidence: 0.9)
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
- service.py
- json
- remote.py
- test_console.py
- cli.py
- shared-app.js
- frontend.test.cjs
- test_ktp_wiki.py
- shared_workspace.test.cjs
- auth.py
- ktp_workspace.test.cjs
- package.json
- pytest
- workspace_result
- console.py
- ktp.js
- protocol.py
- package_docs.py
- create_server
- Claimable Neon
- Operations runbook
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
- evaluation.py
- MemoryError
- Retrieval and evaluation
- pull_request_template.md
- conftest.py
- scripts
- lifespan
- HTTP example (PowerShell)
- AGENTS.md
- RUNNING.md
- memora-mcp

## God Nodes (most connected - your core abstractions)
1. `MemoryError` - 90 edges
2. `create_app()` - 86 edges
3. `MemoryService` - 59 edges
4. `create_mcp()` - 43 edges
5. `StoreInput` - 32 edges
6. `SharedContext` - 32 edges
7. `IdentityRegistry` - 27 edges
8. `utcnow()` - 27 edges
9. `PerspectiveInput` - 26 edges
10. `StrictModel` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Perspectives and time` --references--> `memory()`  [INFERRED]
  README.md → tests/frontend.test.cjs
- `Performance Workflow` --references--> `inspect()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/connect_neon.py
- `Choose CLI or MCP` --references--> `check()`  [INFERRED]
  .agents/skills/neon-postgres/SKILL.md → scripts/check_docs.py
- `HTTP example (PowerShell)` --references--> `perspective()`  [INFERRED]
  README.md → src/memora/api.py
- `HTTP example (PowerShell)` --references--> `sources()`  [INFERRED]
  README.md → src/memora/api.py

## Import Cycles
- None detected.

## Communities (63 total, 13 thin omitted)

### Community 0 - "MemoryError"
Cohesion: 0.08
Nodes (15): IdentityRegistry, User, utcnow(), MemoryService, mutate(), mutate(), mutate(), read() (+7 more)

### Community 1 - "Lakebase Postgres"
Cohesion: 0.05
Nodes (37): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively, Adapt the Hybrid Search, Hybrid Search (+29 more)

### Community 2 - "StoreInput"
Cohesion: 0.17
Nodes (20): PerspectiveInput, StoreInput, shared(), test_archive_timestamps_read_only_and_restart(), test_claimed_identity_cannot_spoof_creator(), test_conflict_resolution_versioning_history_and_reopening(), test_corrupt_json_fails_closed_without_overwrite(), test_invalid_event_inputs() (+12 more)

### Community 3 - "create_app"
Cohesion: 0.04
Nodes (3): create_app(), memory_propose(), test_rotated_console_token_rebinds_cached_sdk_server()

### Community 4 - "SharedContext"
Cohesion: 0.10
Nodes (9): SharedContext, team_app(), test_added_chats_and_sessions_survive_restart(), test_eight_browsers_share_one_graph_with_isolated_private_chats(), test_legacy_data_migrates_without_exposing_private_history(), test_same_chat_cannot_overlap_replies(), test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(), test_sharing_setting_is_captured_when_reply_starts() (+1 more)

### Community 5 - "scripts/shared-context-prototype/server.py"
Cohesion: 0.07
Nodes (18): do_chat(), format_shared(), fresh_state(), Handler, llm(), log_event(), run_inference(), run_summarizer() (+10 more)

### Community 6 - "os"
Cohesion: 0.16
Nodes (6): data(), demo(), data(), demo(), structured(), test_two_real_mcp_agents_share_persisted_memory()

### Community 7 - "Memora buildout plan"
Cohesion: 0.06
Nodes (32): 1. Live agent activity, 2. Agent management, 3. Conflict review, 4. Semantic search, 5. Provenance, 6. Temporal behavior, 7. Evaluation dashboard, 8. Durable storage (+24 more)

### Community 8 - "Neon"
Cohesion: 0.06
Nodes (30): Architecture: How to Use Neon, Backend Primitives, Branch configuration, Branch-First Dev Flow, Choosing the Right Skill, Fetching Docs as Markdown, Finding the Right Page, Function env and `neon deploy` (+22 more)

### Community 9 - "api.py"
Cohesion: 0.15
Nodes (22): AccessInput, AgentCreate, AgentUpdate, ArchiveInput, BranchCreateInput, ClaimOperation, CommitGraphInput, LifecycleInput (+14 more)

### Community 10 - "app.js"
Cohesion: 0.10
Nodes (38): ago(), callTool(), connectDialog(), contextClass(), date(), esc(), loadMemories(), loadSharedContext() (+30 more)

### Community 11 - "create_mcp"
Cohesion: 0.15
Nodes (24): create_mcp(), activity(), actor(), add_perspective(), add_sources(), archive(), conflicts(), history() (+16 more)

### Community 12 - "service.py"
Cohesion: 0.23
Nodes (11): AccessRules, SourceReference, shared(), test_activity_shared_results_are_redacted_after_access_revocation(), test_evaluation_runs_are_persisted_and_scoped(), test_expiry_supersession_and_historical_acl(), test_idempotency_is_atomic_scoped_and_rejects_changed_payload(), test_product_contract_query_diff_commit_and_forget() (+3 more)

### Community 13 - "json"
Cohesion: 0.20
Nodes (5): backlog(), fence(), generate(), write(), test_authenticated_remote_mcp_and_revocation()

### Community 14 - "remote.py"
Cohesion: 0.14
Nodes (3): MCPPathOnly, RegistryVerifier, remote_app()

### Community 15 - "test_console.py"
Cohesion: 0.15
Nodes (13): auth(), client(), test_http_lifecycle_and_identity_binding(), test_private_metadata_is_not_exposed(), test_reads_require_auth(), call(), console(), headers() (+5 more)

### Community 16 - "cli.py"
Cohesion: 0.13
Nodes (15): connection_urls(), inspect(), main(), migrate(), main(), export_backup(), import_backup(), PostgresStorage (+7 more)

### Community 17 - "shared-app.js"
Cohesion: 0.16
Nodes (25): Provision services with neon config, accept(), api(), clearSelection(), drafts, drawGraph(), esc(), graphNames (+17 more)

### Community 19 - "frontend.test.cjs"
Cohesion: 0.17
Nodes (12): assert, fs, html, { JSDOM }, memory(), ok(), script, setup() (+4 more)

### Community 20 - "test_ktp_wiki.py"
Cohesion: 0.11
Nodes (18): KtpWiki, relevance(), terms(), SemanticSearch, contribute(), install_index(), seed(), test_api_admin_review_and_embed_policy() (+10 more)

### Community 21 - "shared_workspace.test.cjs"
Cohesion: 0.14
Nodes (11): assert, copy(), fixture, fs, generated, html, { JSDOM }, response() (+3 more)

### Community 22 - "auth.py"
Cohesion: 0.12
Nodes (4): main(), request(), atomic_json(), digest()

### Community 23 - "ktp_workspace.test.cjs"
Cohesion: 0.17
Nodes (8): assert, copy(), fs, html, { JSDOM }, script, { test }, workspace()

### Community 24 - "package.json"
Cohesion: 0.19
Nodes (12): dependencies, @neon/config@^1.3.2, @neon/env@^1.2.3, devDependencies, jsdom@26.1.0, prettier@3.6.2, name, private (+4 more)

### Community 25 - "pytest"
Cohesion: 0.53
Nodes (4): load(), test_artifact_check_rejects_broken_links_and_credentials(), test_generated_reference_ignores_live_configuration(), test_internal_server_protects_pages_assets_and_traversal()

### Community 26 - "workspace_result"
Cohesion: 0.23
Nodes (11): owned_participant(), participant_name(), shared_context_chat(), shared_context_chat_stream(), shared_context_join(), shared_context_profile(), shared_context_reset(), shared_context_select() (+3 more)

### Community 28 - "ktp.js"
Cohesion: 0.38
Nodes (10): addMessage(), ask(), esc(), load(), mutate(), notice(), renderStatus(), renderSuggestions() (+2 more)

### Community 30 - "package_docs.py"
Cohesion: 0.10
Nodes (10): Choose CLI or MCP, Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Troubleshooting and Neon-Specific Performance, check(), Links (+2 more)

### Community 31 - "create_server"
Cohesion: 0.38
Nodes (5): create_server(), authenticated(), end_headers(), __init__(), send_head()

### Community 32 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 33 - "Operations runbook"
Cohesion: 0.29
Nodes (7): Back up, Common failures, Credential handling, Migration and rollback, Operations runbook, Restore, Start and verify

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

### Community 46 - "evaluation.py"
Cohesion: 0.31
Nodes (6): evaluate(), score(), Config, test_detector_reports_injected_private_event_and_missing_relevant(), test_fixture_meets_acceptance_criteria(), test_no_observations_are_not_reported_as_perfect()

### Community 47 - "MemoryError"
Cohesion: 0.14
Nodes (9): identity(), ktp_ask(), ktp_review(), ktp_stage(), memory_graph_propose(), shared_context_member(), MemoryError, Benchmarks (+1 more)

### Community 52 - "Retrieval and evaluation"
Cohesion: 0.50
Nodes (3): Evaluate with independent labels, Retrieval and evaluation, Search modes

### Community 53 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Behavior, Documentation and operation, Validation

### Community 55 - "conftest.py"
Cohesion: 0.53
Nodes (4): anyio_backend(), disable_background_wiki_network(), identities(), service()

### Community 56 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, check, format, test

### Community 59 - "HTTP example (PowerShell)"
Cohesion: 0.67
Nodes (3): HTTP example (PowerShell), perspective(), sources()

## Knowledge Gaps
- **1 isolated node(s):** `memora-mcp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 368 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Memora` connect `Memora buildout plan` to `HTTP example (PowerShell)`?**
  _High betweenness centrality (0.355) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `MemoryError` (e.g. with `Benchmarks` and `RegistryVerifier`) actually correct?**
  _`MemoryError` has 27 INFERRED edges - model-reasoned connections that need verification._
- **What connects `memora-mcp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MemoryError` be split into smaller, more focused modules?**
  _Cohesion score 0.07887049659201557 - nodes in this community are weakly interconnected._
- **Why does `HTTP example (PowerShell)` connect `HTTP example (PowerShell)` to `Memora buildout plan`?**
  _High betweenness centrality (0.324) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `MemoryService` (e.g. with `generate()` and `IdentityRegistry`) actually correct?**
  _`MemoryService` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `Lakebase Postgres` be split into smaller, more focused modules?**
  _Cohesion score 0.05121951219512195 - nodes in this community are weakly interconnected._