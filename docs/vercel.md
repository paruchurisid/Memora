# Deploy the Memora application to Vercel

Every push runs `.github/workflows/ci.yml`. The deployment job waits for the
package build and CLI evaluation, Python matrix, PostgreSQL integration tests, and frontend tests to pass. Pushes
to `main` deploy to production; pushes to other branches deploy previews. Pull
requests run checks without receiving deployment credentials. You can also run
**Memora checks** manually in GitHub Actions. Local file edits deploy after they
are committed and pushed.

## One-time setup

1. Create a Vercel project for this repository with the repository root as its
   root directory and **FastAPI** as the framework. Do not select the docs site
   or an output directory. Python 3.12 is recommended.
2. Add these repository secrets under **GitHub → Settings → Secrets and
   variables → Actions**:

   | Secret | Value |
   | --- | --- |
   | `VERCEL_TOKEN` | A Vercel access token authorized to deploy this project |
   | `VERCEL_ORG_ID` | The project's Vercel team/account ID |
   | `VERCEL_PROJECT_ID` | The Memora application's project ID |
   | `VERCEL_AUTOMATION_BYPASS_SECRET` | Protection bypass secret, if deployment protection is enabled, for the `/health` smoke check |

   `vercel link` writes the IDs to `.vercel/project.json`, which is ignored by
   Git. The project settings also show these IDs. Keep the token in GitHub
   secrets, never source files or chat messages.
3. In **Vercel → Project → Settings → Environment Variables**, configure the
   runtime values below for **Production** and **Preview**. Use a separate
   database and credentials for previews so branch code cannot change live data.
4. Commit and push these configuration files. Open the **Memora checks** run in
   GitHub Actions; the deployment URL appears in its summary and environment.

`vercel.json` disables Vercel's independent Git auto-deploys so it cannot publish
a commit before CI finishes. GitHub Actions invokes the pinned Vercel CLI and
waits for a Vercel-hosted build to finish, then verifies Memora’s JSON response from `/health` with retries. Production builds are staged with `--skip-domain` and promoted only after that check passes and the commit still heads `main`. A
failed check, build, or runtime startup fails the workflow. Older commits are
skipped when a newer commit has reached the branch before deployment starts.

## Runtime configuration

| Variable | Purpose |
| --- | --- |
| `MEMORA_DATABASE_URL` | Required PostgreSQL connection URL; use TLS and a pooled URL for Neon |
| `MEMORA_IDENTITY_CONFIG` | Required JSON identity seed with `users` and `admin_ids`, in the same format as `memora.local.json` |
| `MEMORA_PUBLIC_URL` | Your HTTPS application origin, e.g. `https://memora.example.com`; defaults to the production domain on production and the deployment URL on previews |
| `LLM_PROVIDER` | `openai` for an OpenAI-compatible hosted provider; defaults to `openai` on Vercel |
| `LLM_BASE_URL` | Provider's HTTPS `/v1` endpoint, e.g. `https://api.openai.com/v1` |
| `LLM_API_KEY` | Provider API key, stored only in Vercel |
| `LLM_MODEL` | Provider model identifier |

Generate strong bearer tokens for the identity seed. Supply at least one user
and an administrator ID to enable agent administration. For example, the shape
is `{"users":[{"id":"owner","role":"owner","teams":[],"token":"REPLACE_WITH_RANDOM_TOKEN"}],"admin_ids":["owner"]}`.
Never deploy the placeholder token. Set `MEMORA_PUBLIC_URL` only for Production
when using a custom domain; previews should use their generated origin so MCP
host/origin checks work. Without a configured hosted model, chat uses its existing
mock response mode. A local Ollama server cannot be reached at loopback from Vercel.

The runtime uses the existing PostgreSQL tables for memories and adds
`memora_documents` for identities, browser sessions/chats, and wiki review state.
Row locks serialize read/modify/write operations across replicas. Identity JSON
seeds an empty database once; later restarts never overwrite rotated tokens or
administrator changes. Manage subsequent identities through the authenticated
application. Schema initialization is additive and requires table-creation
privileges, matching the existing PostgreSQL adapter.

Only model caches use `/tmp`. Local JSON data is **not** uploaded or migrated:
the first deployment starts with empty chats and wiki state. If reusing existing
PostgreSQL memory tables, back up the database before rollout. The existing
`memora backup` command covers memory tables, not the new auxiliary documents;
use a database backup for the complete application state.

## Serverless operation

FastAPI serves the UI, assets, REST API, and stateless HTTP MCP from the same
origin. Startup is deferred until runtime, so builds do not need database secrets
or contact the database. `.vercelignore` excludes local credentials, demo data,
model caches, and development environments from uploads.

Requests have a 300-second limit. A distributed reply lease prevents concurrent
replies to one chat and expires after 330 seconds if a worker is terminated.
Background wiki polling is disabled; use the review desk's **Sync** action to
refresh the published wiki. Wiki changes use the existing reviewed export flow;
do not set `KTP_WIKI_SOURCE_DIR` to a local source tree on Vercel. The Slack
Socket Mode bot remains a separate, continuously running process.

Local semantic embeddings are downloaded into temporary cache on demand and can
increase cold-start time. If a model cannot load, semantic queries report their
existing unavailable error; lexical retrieval remains available. Monitor Vercel
logs and `/health` after the first deployment. Protect internal deployments with
Vercel's access controls as appropriate for your team.

To roll back, redeploy a previous successful deployment in Vercel. Database data
is shared between production deployments and is not rolled back with code.
