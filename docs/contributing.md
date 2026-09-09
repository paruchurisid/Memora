# Maintaining these docs

## Sources of truth

| Content | Edit |
| --- | --- |
| Guides and decisions | Markdown files under `docs/` |
| Prioritized tally | `docs/backlog.json` |
| Release behavior and known limits | `docs/changelog.md` |
| HTTP routes and input schemas | Python routes/models; build regenerates the reference |
| MCP definitions | Tool functions; build regenerates the reference |
| Code symbol locations | Python source; build regenerates the code map |
| Navigation and theme | `mkdocs.yml` and `docs/assets/` |

Do not edit `docs/generated/` by hand. The pre-build hook refreshes it for both local serving and CI. Generated files identify the base commit and a hash of the Python and console source, so uncommitted code changes are visible in the fingerprint.

## Backlog states

Use `planned`, `in_progress`, `blocked`, or `done`. Every item has a stable ID, priority, area, effort estimate, dependencies, and acceptance criterion. Mark done only when its criterion is met; the tally counts everything not done as open. Change the data file once and rebuild to update the page.

## Changelog entry

```markdown
## YYYY-MM-DD — Short change title

- Behavior: concrete user-visible change.
- Code: affected modules or interfaces.
- Validation: checks actually run and their outcome.
- Operations: migration, configuration, or rollback impact; say none if applicable.
```

Write a guide change when behavior changes, rather than relying only on the changelog. Generated schemas cover syntax, not intent or operational tradeoffs. A PR template prompts authors to keep these aligned; review is still necessary.

## Local refresh

```sh
uv run --extra docs mkdocs serve --dev-addr 127.0.0.1:8001
```

The server watches documentation, application source, generator code, and package metadata. It rebuilds the search index and reference pages after changes. No scheduled automation or agent background monitoring is required.

## Build safety

The generator uses explicit source files and an isolated synthetic identity. It never reads `memora.local.json`, `data/`, database environment variables, or production records. The static output is checked for internal links and credential-like strings. Do not paste secrets into Markdown; the build check is a guard, not a complete data-loss prevention system.
