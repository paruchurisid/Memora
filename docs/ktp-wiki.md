# KTP wiki knowledge workspace

Open `/ktp` from the **KTP wiki** link in Memora. It contains a suggested-edit review desk and an assistant grounded in the deployed [KTP Chapter Playbook](https://ktp-internal-docs.vercel.app/index.html).

## Run locally

```sh
uv sync --frozen --extra dev
# Only initialize if you do not already have a configuration:
uv run memora init
uv run memora ktp-sync
uv run memora serve
```

`ktp-sync` imports the published MkDocs search index and prepares the local BGE sentence embedding model. The first run downloads model weights. The server also refreshes the published index at startup and every five minutes; set `KTP_WIKI_SYNC_SECONDS=0` to disable background refresh, or set a different interval in seconds (minimum 30). Failed refreshes retain the last successful index. A reviewer can sync immediately from the review desk.

The assistant uses `BAAI/bge-small-en-v1.5` vectors, cosine similarity, overlapping text chunks, and numbered links to retrieved passages. It uses the existing server-side `LLM_*` configuration to synthesize answers. Without a configured or reachable model it shows the relevant published passages. For local generated answers, start Ollama and install the configured model (`llama3.2:3b` by default). `LLM_MODEL=''` runs the workspace in preview mode with passage retrieval and mock conversation responses.

## Sharing and suggestions

Sharing starts off for each chat. Turn on **Share notes** before sending a KTP-related message. Explicit `KTP` or `Kappa Theta Pi` mentions start a KTP topic; consecutive shared follow-ups with overlapping topic words can also contribute. Unrelated messages and private turns break that topic continuity. This conservative classifier can miss implicit KTP discussions; mention KTP when beginning a new topic.

Suggestions contain the shared **user message**, its author and turn, a proposed destination, and the existing published page text. Assistant replies are excluded to avoid turning generated claims into wiki facts. The first version proposes additions, rather than automatically rewriting existing policies. Reviewers should turn questions or informal messages into verified, useful prose, and select the correct page before approval.

Private messages are excluded from classification, source material, and retrieval. Suggestions are generated at chat completion. If capture fails, review-desk reads reconcile the durable shared turns. Duplicate messages do not create duplicate suggestions, including across restarts.

## Review and publication

1. Join the workspace to see shared suggestions. Anonymous readers can use the published-wiki assistant, but cannot see conversation drafts.
2. Choose **Reviewer access** and enter an administrator token from `memora.local.json`. Tokens stay in page memory and are cleared from the input. They are never stored in browser storage. Only administrators can approve, reject, export, sync, or stage source updates.
3. Expand a suggestion to inspect its source, destination, current comparison, and proposed addition. Edit the draft and choose **Save & refresh comparison**. Review the refreshed text before approving.
4. Approve or reject. Version checks prevent concurrent reviewers overwriting one another; approval also refuses a stale published-page comparison.
5. Export approved Markdown and apply it to the wiki’s source. Deploy the wiki through its normal workflow.
6. Sync after deployment. A suggestion becomes **Published** only when its proposed text appears on the target page in the deployed search index.

Pending, rejected, approved, and staged conversation text is never added to assistant retrieval. An administrator’s approval alone does not make it published knowledge. All answers use the deployed index, including normal wiki updates made outside Memora.

## Optional source and sidebar integration

The live wiki connection is intentionally deferred. The application does not modify or redeploy the Vercel site. Approved Markdown export is available without a connected source repository.

When ready, set `KTP_WIKI_SOURCE_DIR` to the wiki’s Markdown docs directory and restart Memora. **Stage in wiki source** appends an approved addition to the existing file. The adapter maps published `foo/index.html` to `foo/index.md`, and `foo.html` to `foo.md`; it requires explicit `.html` paths, as used by the linked deployment. It refuses missing files and paths or symlinks outside the configured directory. An embedded suggestion marker makes retries idempotent. Staging still requires the normal wiki deployment before the assistant sees the addition.

The optional sidebar loader is served at `/assets/ktp-widget.js`. Add the following to the wiki’s MkDocs configuration, substituting the deployed HTTPS Memora origin:

```yaml
extra_javascript:
  - https://YOUR-MEMORA-HOST/assets/ktp-widget.js
```

The loader embeds `/ktp/assistant` in an isolated iframe and loads it only when opened. That route permits framing by the specific KTP wiki origin and Memora itself; other Memora routes retain their frame restrictions. The iframe exposes only public, published-wiki retrieval. Reviewer credentials are never embedded. Both sites must use HTTPS for a deployed integration, and the wiki’s own CSP must allow the script and iframe origin.

## Storage and scope

`data/ktp_wiki/wiki.json` stores the deployed index, review history, version numbers, and suggestions; writes use a file lock and atomic replacement. Embedding weights live under `data/ktp_wiki/models`. Text embeddings use the existing bounded, content-addressed cache, so changed published chunks are embedded on the next retrieval. Include the KTP directory alongside `shared_context.json` in filesystem backups; the separate memory-event backup API does not include these workspace files.

This builds on Memora’s existing single shared workspace and browser-owned conversations. It does not add account sign-in, chapter-specific tenant boundaries, wiki repository discovery, automatic Git commits, or Vercel deployment. The imported deployment is publicly accessible; a future private wiki needs its own authenticated read and retrieval policy before private content is indexed.
