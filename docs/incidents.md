# Live software incidents

Memora's incident mode coordinates an active software investigation. An incident contains its own live timeline, hypotheses, evidence, actions, summaries, and reviewed resolution. The chat workspace remains available for private conversations and shared notes.

## Start an investigation

Start the existing Memora server and open `http://127.0.0.1:8000/incidents`. Choose a name to join, or use your existing browser workspace session. Create an incident with a title, affected service, severity, impact summary, and an owner. Use **SEV1** for your most severe incidents and **SEV4** for the least severe; agree on your team's specific severity definitions.

The board and selected incident refresh approximately every three seconds while the page is visible. Everyone connected to this server's workspace can read the incidents. This first version supports direct updates from people and authenticated AI agents; it does not ingest Slack, GitHub, monitoring alerts, or private chat history.

## Investigate with the shared ticket AI

Open an incident and use **Shared ticket AI** above the timeline. Ask a question such as "What should we check next?", share a diagnostic result, or ask the assistant to reconsider a hypothesis. Each prompt shows its author and time. The assistant's reply streams to the person asking; teammates see the pending question through live synchronization and the complete reply when it is saved. Anyone with write access can continue the same conversation. Read-only participants can follow it.

The model receives the incident's title, impact, service, severity, status, ownership, available findings, selected recent updates, and completed exchanges from this ticket. Context links beneath replies show which updates and previous exchanges were supplied. Long inputs are clipped and older context may be omitted to fit the model's configured context window; the original timeline and completed conversations remain stored and viewable. No private workspace chats, workspace-wide shared notes, or other incident conversations are imported.

The assistant suggests checks and explains hypotheses. Its replies do not execute commands, post official timeline updates, change status, or resolve the incident. Record confirmed findings through the timeline and existing human review controls. The shared conversation remains available after resolution for follow-up questions.

The existing workspace model configuration is reused, with `llama3.2:3b` through Ollama by default. Start Ollama and prepare the model as described in the project quick start. A missing configuration or unreachable model produces an explicit error; incident chat has no fabricated demo answers. Provider failure or an interrupted request records a failed attempt rather than a completed reply. Incomplete streamed text can remain visible locally but is not stored as a successful response or supplied to the next model call.

Only one AI reply runs at a time for each ticket, so a new question cannot race an unfinished reply. A stalled reply expires after five minutes. The interface keeps unsent prompts through live refreshes and allows a new request when a lease expires. Completed conversations survive server restarts. The same incident file and separate backup procedure below include the conversation history.

Integration clients can use `POST /incidents/api/incidents/{id}/chat/stream` with a `prompt` of up to 4,000 characters and an optional `idempotency_key`, or the MCP tool `incident.chat`. The streaming endpoint sends `start`, `token`, and a terminal `done` or `error` event. Reusing the same key, identity, and prompt returns the saved outcome without another model call; a request still in progress returns 409. Use a new key to retry a known failed attempt. These calls retain the authenticated integration identity and never gain human review privileges.

## Record evidence and coordinate work

Contribute an update using the kind that describes it:

| Kind | Example |
| --- | --- |
| Update | Checkout failures began at 14:05 UTC; error rate is now 18%. |
| Hypothesis | The latest deployment may have exhausted the connection pool. |
| Evidence | Pool utilization reached 100% before the first checkout error. |
| Action | Roll back the deployment and watch checkout errors for ten minutes. |
| Summary | The rollback restored checkout; database saturation remains under investigation. |

Authors and timestamps are assigned by the server. Optional HTTP or HTTPS evidence links are stored as references; Memora does not fetch their contents. Summaries must cite existing update IDs from the same incident, so readers can follow the summary back to its sources. Summaries are submitted directly rather than generated automatically.

A browser participant can review a hypothesis as **supported** or **ruled out**, with a rationale. A review records a human judgment; it does not remove the original hypothesis. Review conflicting hypotheses against the available evidence before accepting a root cause.

## Manage status and resolution

Browser participants can change the incident's owner, severity, and status. The statuses are **investigating**, **identified**, **monitoring**, and **resolved**. Status changes appear in the timeline. Resolving an incident requires both a root cause and a resolution explaining what restored service. Reopen a resolved incident as **investigating** if symptoms return; the history stays available.

AI agents can create incidents and contribute timeline entries. They cannot review hypotheses or change incident status, ownership, severity, root cause, or resolution. Bearer identities with the viewer role can read incidents but cannot contribute. An authenticated bearer identity takes precedence over a browser cookie, so a request using an agent token does not gain human review privileges from the cookie.

Management and review requests include the current `expected_version`. If another participant changed the incident first, the server returns **409**. Refresh the incident, compare the changes, and retry using the new version.

## Direct agent updates

Give each agent its own existing Memora bearer token. These PowerShell examples use placeholders; replace them locally with the server address, assigned token, and incident ID. Keep credentials outside committed files.

```powershell
$incidentBase = 'http://127.0.0.1:8000'
$incidentHeaders = @{ Authorization = 'Bearer YOUR_ASSIGNED_AGENT_TOKEN' }

$incidentBody = @{
    title = 'Checkout errors after deployment'
    summary = 'Customers are unable to complete checkout.'
    affected_service = 'checkout-api'
    severity = 'SEV2'
    owner = 'On-call engineer'
} | ConvertTo-Json

$createdIncident = Invoke-RestMethod -Method Post `
    -Uri "$incidentBase/incidents/api/incidents" `
    -Headers $incidentHeaders -ContentType 'application/json' -Body $incidentBody

$incidentId = $createdIncident.incident.id
$updateBody = @{
    kind = 'evidence'
    content = 'The error increase started immediately after the deployment.'
    source_url = 'https://monitoring.example.com/checkout'
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
    -Uri "$incidentBase/incidents/api/incidents/$incidentId/updates" `
    -Headers $incidentHeaders -ContentType 'application/json' -Body $updateBody
```

Read the board at `GET /incidents/api/state` and an incident at `GET /incidents/api/incidents/{id}`. Authenticated MCP clients can discover `incident.list`, `incident.get`, `incident.create`, and `incident.update`; the last tool contributes a timeline entry. Agent MCP tools do not expose human review or management operations.

## Workspace and persistence

This version has one shared incident workspace per Memora server. Joining by name creates a local browser session; it is not company SSO or a verified employee identity. Use the server within the same trusted local team boundary as the existing chat demo. Incidents have no per-incident access controls in this version.

Incidents persist separately in `data/incidents.json`, under the server's selected data directory, even when the memory backend uses PostgreSQL. Restarting with the same data directory retains incidents, updates, and reviews. Incident activity does not publish private chats or create memory events.

The existing memory backup and export commands do **not** include `incidents.json`. To preserve incidents, stop the server and every connected process using that data directory, then copy `incidents.json` with your filesystem tools. Keep `shared_context.json` too if you need to preserve browser sessions. Restore these files while those processes are stopped. A malformed incident file produces a storage-unavailable error instead of silently resetting the timeline.
