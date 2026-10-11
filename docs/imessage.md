# Text Memora from iMessage

The iMessage bridge lets you text a dedicated Blooio number and receive replies
from Memora's configured model. Each sender/chat has persistent private history.
It is independent of browser chats and never reads or publishes team shared notes.
This is conversational assistance; it does not execute tools or take actions in
external accounts.

## Activate

1. Provision an iMessage-enabled number and API key in the
   [Blooio dashboard](https://app.blooio.com/).
2. Put Memora behind an HTTPS reverse proxy or development tunnel. Expose only
   `POST /integrations/imessage/webhook` to the internet. The browser workspace is
   a local demo with public joining; do not expose the entire app to enable texting.
3. Register that HTTPS URL as a Blooio **v4** webhook (payload version
   `2026-10-01`). Save the returned `signing_secret`.
4. Export the following in the process environment before starting Memora:

   ```sh
   export BLOOIO_API_KEY='your-api-key'
   export BLOOIO_WEBHOOK_SECRET='your-signing-secret'
   export IMESSAGE_ALLOWED_SENDERS='+15551234567'
   uv run memora serve
   ```

   Replace the allowlisted number with your own exact E.164 number (or Apple ID
   email). Multiple senders are comma-separated. An empty allowlist disables the
   integration. `.env.example` is a template; the server does not automatically
   load `.env` files.
5. Keep your configured model running. The existing Ollama default works; the
   usual `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL` settings also
   apply. Mock responses are never sent through iMessage.
6. On your iPhone, open Messages, start a conversation with the provisioned number,
   and send “Remember my favorite color is blue.” Follow with “What's my favorite
   color?” to check continuity. Restart Memora and repeat to check persistence.

No number is purchased, webhook registered, or real message sent by the repository
setup/tests. These activation steps require your provider account and live server.

## Supported behavior

- One-to-one inbound iMessages containing text, up to 8,000 characters.
- Replies use the inbound chat ID, preserving the provider's sender and recipient.
- Only configured senders are accepted. Outbound echoes, group messages, SMS,
  delivery events, and empty/attachment-only messages are acknowledged and ignored.
  Attachments accompanying text are not downloaded or sent to the model.
- Signatures authenticate the raw body with HMAC-SHA256 and a five-minute clock
  tolerance. Keep the server clock accurate. Body size is capped at 64 KiB.
- SQLite stores the inbox, reply, deduplication identifiers, and recent history at
  `data/imessage.sqlite3` (or the configured storage directory). Treat it as private
  chat data, include it in encrypted backups, and set directory access accordingly.
- A worker starts with the web server. A cross-process file lock serializes reply
  processing. The deployment must use one shared local data directory. Separate
  replicas with independent disks are not supported.
- The webhook acknowledges only after durable insertion. Provider retries cannot
  enqueue the same event/message twice. The worker preserves chat order, caches
  generated replies before sending, and uses stable outbound idempotency keys.
- Model/transport errors and provider 5xx errors get at most six attempts with
  bounded backoff. Provider 4xx errors are terminal; 429 is retried only with a
  numeric `Retry-After`. Unsent messages expire after 23 hours, before the provider's
  24-hour idempotency window. Failed replies are not automatically replayed.
- `accepted` in the local outbox means accepted by the provider, **not delivered**
  to the phone. Delivery receipt tracking is not implemented.

## Troubleshooting and operations

A 503 at the webhook means configuration is incomplete or the queue is full. A 401
means the signature or timestamp is invalid. A 422 means the signed payload is
malformed or missing required fields. Valid ignored events still receive 202.

The worker logs sanitized error categories without phone numbers, message text,
or provider response bodies. Inspect counts locally without exposing conversation
contents:

```sh
sqlite3 data/imessage.sqlite3 'SELECT status, count(*) FROM messages GROUP BY status;'
sqlite3 data/imessage.sqlite3 'SELECT seq, status, attempts, error FROM messages WHERE status="failed";'
```

Fix model credentials, provider restrictions, or connectivity before asking the
sender to send a new message. Replaying an already accepted webhook intentionally
does not resend a failed reply. A crash after generation but before its SQLite
commit can regenerate that reply; a crash after sending uses the same provider
idempotency key. The worker processes one reply at a time and is intended for a
small personal pilot, not high-volume messaging. Records are retained until an
operator removes them; no automatic retention cleanup or browser account linking
is included. The model receives the last four accepted exchanges from that chat.

Provider contracts: [webhooks](https://docs.blooio.com/webhooks),
[signature verification](https://docs.blooio.com/webhook-signatures), and
[message sending](https://docs.blooio.com/message-sending).
