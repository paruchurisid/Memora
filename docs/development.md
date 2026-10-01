# Testing and releases

## Local checks

```sh
uv sync --frozen --extra dev --extra docs
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
npm ci
npm test
npm run check
uv run --extra docs mkdocs build --strict
```

Set `MEMORA_TEST_ADMIN_URL` to a local/test database account allowed to create and drop disposable `memora_test_*` databases for PostgreSQL integration. Without it, those tests skip. Never point this setting at an unrestricted production account for convenience.

`npm test` runs the active shared-workspace UI checks. `tests/frontend.test.cjs` still targets the prior memory-console markup and needs an updated fixture before it can run against the rebuilt home page.

The last full application suite before the Neon follow-up passed 55 backend tests. The follow-up added one migration test and passed 16 targeted backend tests plus 9 frontend tests. These are historical verification records, not a substitute for checking the current CI run.

## Change workflow

1. Implement a bounded change and relevant tests.
2. Update the affected handbook guide and add a dated changelog entry with behavior, validation, and migration impact.
3. Update backlog status if the acceptance criterion is met.
4. Build docs. Generated routes, schemas, tools, and source symbols refresh from the working tree.
5. Review both the code and the documentation artifact before release.

## Release independence

The documentation workflow produces a standalone artifact on pushes and pull requests. Promoting that artifact does not restart Memora or change Neon. Deploy the docs with the source fingerprint/commit that matches the code release you want to document. Do not treat the latest development docs as an assertion that the same version is in production.
