# Live software incidents

Memora's incident mode coordinates an active software investigation. An incident contains its own live timeline, hypotheses, evidence, actions, summaries, and reviewed resolution. The chat workspace remains available for private conversations and shared notes.

## Start an investigation

Start the existing Memora server and open `http://127.0.0.1:8000/incidents`. Choose a name to join, or use your existing browser workspace session. Create an incident with a title, affected service, severity, impact summary, and an owner. Use **SEV1** for your most severe incidents and **SEV4** for the least severe; agree on your team's specific severity definitions.

The board and selected incident refresh approximately every three seconds while the page is visible. Everyone connected to this server's workspace can read the incidents. This first version supports direct updates from people and authenticated AI agents; it does not ingest Slack, GitHub, monitoring alerts, or private chat history.

## Investigate with the shared ticket AI

Open an incident and use **Shared ticket AI** above the timeline. Ask a question such as "What should we check next?", share a diagnostic result, or ask the assistant to reconsider a hypothesis. Each prompt shows its author and time. The assistant's reply streams to the person asking; teammates see the pending question through live synchronization and the complete reply when it is saved. Anyone with write access can continue the same conversation. Read-only participants can follow it.

The model receives the incident's title, impact, service, severity, status, ownership, available findings, selected recent updates, and completed exchanges from this ticket. Context links beneath replies show which updates and previous exchanges were supplied. Long inputs are clipped and older context may be omitted to fit the model's configured context window; the original timeline and completed conversations remain stored and viewable. No private workspace chats, workspace-wide shared notes, or other incident conversations are imported.

### Catch me up

Choose **Catch me up** beside the ticket AI to generate a shared handoff. It covers current impact/status, confirmed facts, current hypotheses, ruled-out ideas and unsuccessful attempts, and next steps. The context selection prioritizes recorded actions and reviewed hypotheses so recent discussion does not automatically displace older findings. The model distinguishes proposed checks from actions actually performed and links its supplied evidence and conversation sources.

The recap is saved as an attributed `catch_up` exchange in the same conversation. Teammates can follow up on it, and an unsent custom question stays in the composer. A recap does not approve a root cause, perform an action, or change ticket status. Input is bounded like an ordinary reply; missing or omitted evidence should be identified rather than invented.

### Suggest next steps

Choose **Suggest next steps** for a short investigation plan grounded in the current ticket. The shared reply covers what is known, recorded attempts and their outcomes, and up to three checks with an explanation of what each would test. It considers reviewed hypotheses, failed attempts, temporary mitigations, and reviewed related tickets. A repeated action should explain which changed condition makes another attempt useful.

Suggestions are saved as `next_steps` exchanges in Shared ticket AI. They remain proposed checks; they do not become confirmed findings or performed actions. Review the linked source updates, record the action you choose under **Fix attempts**, and report its actual outcome. Missing evidence and context limits still apply.

### Track fix attempts and outcomes

Use **Fix attempts** to record a specific action and distinguish **Not tested**, **Worked**, **Failed**, and **Helped temporarily**. Tested outcomes require a result explaining what happened, such as "Errors stopped for 15 minutes, then returned." A worked attempt does not automatically resolve the incident. The tracker does not run commands or apply changes.

Teammates see the same attempt records. A person can revise an outcome when new evidence arrives; each change appends an attributed timeline entry and keeps earlier reports. The AI receives bounded attempt records with source links, so it can explain an earlier failure or temporary recovery when suggesting next steps or recapping the ticket. Older free-form **Action** entries remain in the timeline; they are not automatically converted into structured attempts or assigned an inferred outcome.

Browser participants may report outcomes. Authenticated agents can create **Not tested** proposals, and viewers can only read. Updating an outcome requires the current incident `expected_version`; a concurrent change returns 409. Resolved tickets must be reopened before recording or changing an attempt. Recording attempts works even when the AI model is unavailable.

Integration clients create attempts with `POST /incidents/api/incidents/{id}/attempts` and `{ "action": "Inspect the cleanup path", "outcome": "not_tested" }` (201). Browser participants can update an outcome using `PATCH /incidents/api/incidents/{id}/attempts/{attempt_id}` with `expected_version`, `outcome`, and `result`. An action is limited to 2,000 characters and a result to 4,000. MCP exposes `incident.attempt` for untested proposals; it does not expose a tool that confirms a human outcome.

### Similar tickets and earlier fixes

Creating a ticket automatically starts a related-ticket check. Creation returns promptly while the configured AI reviews a shortlist of up to six relevant/recent earlier tickets, including open investigations and resolved incidents. Retrieval uses local term similarity with service and symptom vocabulary, then the model selects and explains relevant cases. It is a shortlist review, not an exhaustive semantic search guarantee across an arbitrarily large workspace.

The **Similar tickets** panel links matches to their original tickets and shows the prior root cause/fix, why the case may be related, and suggested checks before reusing a fix. An assessment can indicate a potentially reusable fix, possible recurrence or regression, related active investigation, or uncertainty. An open ticket is never presented as an accepted reusable fix. Reopened tickets retain their historical fix so a team can investigate whether it was incomplete or stopped working.

Source snapshots record their decision version. A match warns if its source has since reopened or changed; the old fix remains historical, alongside the current source status. Changes to this ticket's own evidence also mark its earlier check as stale. Use **Check again** to refresh the comparison. Chat-only activity does not invalidate a decision snapshot.

Choose **Compare this fix** on an AI-reviewed match for a deeper comparison in the shared conversation. The reply explains the earlier cause and fix, matching evidence, important differences, and checks before reuse. For example, the previous outage may have had a pool limit of 5 while the current one already has 50; the old capacity fix may only postpone another failure. The comparison identifies uncertainty and uses the selected historical snapshot, including any stale-source warning. Recheck related tickets when you need a fresh assessment. Unreviewed fallback matches need an AI review before this comparison is available.

Related checks use shared ticket details, timeline evidence, and reviewed resolution records. They do not read private workspace history or other tickets' raw AI conversations. Selected AI-reviewed match summaries may be supplied to normal ticket chat and Catch me up, clearly marked as historical evidence rather than facts proven about the current incident. Fallback matches awaiting AI review are displayed for manual inspection and are not automatically included in assistant context.

If the model is unavailable or its structured result fails validation, ticket creation still succeeds. Any local candidates shown are labelled as needing AI review. Invalid ticket IDs, fabricated evidence IDs, and unsupported result fields cannot become reviewed matches. Checks have a five-minute lease; expired checks can be retried. No matching result applies a fix or resolves a ticket automatically.

Local Ollama reviews use a constrained JSON schema with the supplied ticket and evidence IDs, following [Ollama's structured-output interface](https://docs.ollama.com/capabilities/structured-outputs). Server validation still checks each reference before accepting a review.

Integration clients can refresh using `POST /incidents/api/incidents/{id}/related` (202 plus the current incident; processing continues in the background). MCP provides `incident.related` for a synchronous check, `incident.catch_up` for a shared recap, `incident.next_steps` for suggested checks, and `incident.compare_fix` with `related_incident_id` for the selected comparison. The existing chat streaming endpoint accepts `purpose: "catch_up"`, `"next_steps"`, or `"compare_fix"`; the last also requires `related_incident_id`. Supply a nonempty `prompt`; the server replaces it with the canonical instruction for these contextual actions and preserves idempotent retry behavior. These replies use the same configured model and shared conversation as ordinary ticket chat.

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

Incidents persist separately in `data/incidents.json`, under the server's selected data directory, even when the memory backend uses PostgreSQL. Restarting with the same data directory retains incidents, updates, reviews, fix attempts, and shared AI exchanges. Incident activity does not publish private chats or create memory events.

The existing memory backup and export commands do **not** include `incidents.json`. To preserve incidents, stop the server and every connected process using that data directory, then copy `incidents.json` with your filesystem tools. Keep `shared_context.json` too if you need to preserve browser sessions. Restore these files while those processes are stopped. A malformed incident file produces a storage-unavailable error instead of silently resetting the timeline.
