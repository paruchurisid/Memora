# Implementation progress

This is the current handoff record for the local Memora MVP. The existing Python/FastAPI application was retained because it already provides the working persistence, authenticated HTTP/MCP transports, browser console, evaluation harness, and documentation platform described in `BUILDOUT_PLAN.md`.

## Verified on 2026-09-18

- Backend: `uv run pytest -q` — **58 passed, 3 skipped**. The skips are environment-dependent PostgreSQL checks.
- Frontend: `npm test` — **9 passed**.
- Static checks: `uv run ruff check .`, `uv run ruff format --check .`, JavaScript syntax checks, and `uv build` — **passed**.
- Documentation: `uv run pytest -q tests/test_docs.py tests/test_buildout.py`, `uv run mkdocs build --strict`, and `uv run python scripts/check_docs.py` — **passed**.
- Evaluation: `uv run memora evaluate` — deterministic lexical fixture run passed with 100% authorized recall, 100% precision, and 0% observed leakage in the main run. Its privacy negative control detected the injected unauthorized event; this is a test result, not a security proof.

## Product contract slice

Added authenticated HTTP and official MCP operations for `memory.query`, `memory.propose`, `memory.diff`, `memory.commit`, and `memory.forget`. Queries return a snapshot identity, freshness, authorized citations, and unresolved conflicts. Proposals remain attributed until an owner commits a selected perspective with an expected version. Diffs are permission-filtered across recorded revisions. Forgetting clears managed payloads, history, and conflicts while retaining a minimal tombstone; it does not claim to erase already delivered client data or operator backups.

The release graph now adds persisted branches, typed claim operations, proposal records, append-only commits with parent edges, conservative three-way merges, explicit merge-conflict records, and compensating reverts. Branch heads are checked atomically under the existing JSON/PostgreSQL transaction lock.

Reviewed branch snapshots can be published through `memory.publish` by a workspace owner. Publication creates a new shared event and intentionally keeps branch lineage and private evidence out of the shared payload.

## Working surface

The runnable surface is documented in [README.md](../README.md): JSON or PostgreSQL persistence, authenticated FastAPI routes, official MCP stdio and Streamable HTTP transports with 22 tools, the browser console/tool explorer, two-agent demonstrations, reset/backup workflows, and the evaluation CLI. `BUILDOUT_PLAN.md` contains the detailed implementation record and deliberate limitations.

## Remaining limitations

This is a centralized local MVP, not a production deployment. It uses static local bearer credentials, trusted operator-side configuration/backups, a small JSONB PostgreSQL adapter, and deterministic/local retrieval by default. OAuth, public deployment hardening, full bitemporal semantics, external side-effect execution, and broad benchmark claims remain out of scope. No browser test runner beyond the existing jsdom interaction suite is installed in this checkout.
