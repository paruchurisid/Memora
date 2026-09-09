# Deploy the documentation separately

## Build the artifact

```sh
uv sync --frozen --extra docs
uv run --extra docs mkdocs build --strict
uv run --extra docs python scripts/check_docs.py
uv run --extra docs python scripts/package_docs.py
```

The result is `site/`: HTML, styles, scripts, the search index, and generated JSON references. No Memora server, database connection, or model is needed to serve it. Build from the repository root so references can be generated from the matching source.

The packaging command creates `dist/memora-docs-0.2.0.zip`, including the static site, independent server, password-creation utility, pinned server dependency, and startup instructions. Extract it on a separate host and follow `RUNNING.md`; the Memora repository is not required at runtime.

The artifact contains internal engineering information. Host it behind an access gate. The included standalone server protects every page, asset, and search index with HTTP Basic authentication; `/healthz` exposes only process availability. Use TLS at your reverse proxy for remote access.

## Protected standalone server

Create a credential file without putting a plaintext password in shell history:

```sh
uv run --extra docs python scripts/docs_password.py --user memora
uv run --extra docs python docs/deploy/server.py --password-file data/docs.htpasswd
```

Open `http://127.0.0.1:8001/` and enter that username/password. The credential file contains a bcrypt hash and refuses overwrite; create a new file for rotation and restart with it. The account is documentation-only and does not grant Memora access. This simple gate has one shared account; use a team identity proxy for individual accounts and centralized offboarding.

## Container

Build the artifact first, then:

```sh
docker compose -f docs.compose.yaml up --build -d
```

The container copies only the generated artifact and standalone server. It runs as a non-root user with a read-only filesystem; the credential hash is mounted as a runtime secret, never baked into the image. It binds host port 8001 to loopback by default. The Docker build uses a scoped ignore file so database files and agent credentials cannot enter its build context.

For a remote host, put a TLS reverse proxy in front of the container and restrict direct access to its HTTP port. The bundled server is designed for a small internal handbook, not high-volume public traffic.

## Other hosts

The static `site/` artifact can be hosted on an internal static host or behind your organization's SSO gateway. Gate the entire origin, including `search/search_index.json` and `generated/` downloads. The static artifact alone has no built-in authentication.

The included CI workflow runs on pushes and pull requests, builds references from the checkout, validates the result, and uploads a versioned artifact. It does not automatically publish internal docs to a public host. Connect your deployment pipeline to a reviewed artifact, or rebuild the container from the selected release commit. No host account or deployment destination has been configured by this change.

## Ongoing updates

For local editing, `mkdocs serve` rebuilds after source/documentation changes. For deployment, a new commit produces a new CI artifact. Promote the selected artifact or rebuild the standalone image; the Memora API and Neon database remain independent. [Maintain guides and changelog entries alongside code](contributing.md).
