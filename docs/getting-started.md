# Quick start

## Fresh checkout

Use Python 3.11+ and uv. Node is needed for console tests, not the running API.

```sh
uv sync --frozen --extra dev --extra docs
uv run memora init
uv run memora serve
```

`init` creates local identities and refuses to overwrite an existing configuration. Open `http://127.0.0.1:8000/`, select **Connect agent**, and supply your assigned token. The initial owner can manage identities; an owner does not automatically see another user's private memories.

## Existing configured workspace

Skip `init`. `memora serve` reads the existing identity file and active backend selection. Database selection is explicit `--database-url`, then `MEMORA_DATABASE_URL`, then `data/runtime.json`, otherwise JSON. The currently configured workspace uses Neon, so it needs network access but does not need the old local PostgreSQL process.

Do not use production credentials for automated tests. The test suite constructs isolated workspaces; PostgreSQL integration uses disposable databases.

## Prepare semantic retrieval

```sh
uv run memora prepare-search
```

First use downloads the local embedding model. Memories are not sent to a model service. Warm lexical requests do not require model initialization.

## Run the documentation platform

```sh
uv run --extra docs mkdocs serve --dev-addr 127.0.0.1:8001
```

The docs server is separate from port 8000 and remains usable when the Memora API is stopped. The development server is for local use. [Use the protected container for deployment](deployment.md).
