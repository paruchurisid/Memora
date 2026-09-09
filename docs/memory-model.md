# Memory, conflicts, and time

## Event lifecycle

An event has an immutable ID, authenticated creator, content, context, ACL, tags, interpretations, optional sources, lifecycle metadata, and a version. The server assigns creation/access/update metadata. Occurrence `timestamp` is separate from server creation time and must be timezone-aware and not future-dated.

```json
{
  "content": "Release report requested",
  "context_tag": "shared",
  "tags": ["release"],
  "access_rules": {
    "owner": ["agent_1"],
    "editors": ["agent_2"],
    "viewers": []
  },
  "perspective": {"interpretation": "Routine request", "confidence": 0.9},
  "idempotency_key": "release-request-001"
}
```

An identical store retry with the same per-user idempotency key returns the original result. Different inputs using that key fail with 409. IDs in examples are illustrative; obtain actual IDs from the service.

## Perspective and arbitration

Interpretations are additive and retain authenticated authorship and confidence. An owner resolves a conflict using a perspective ID, reason, optional evidence, and expected event version. A new perspective clears the current winner while retaining prior resolutions. Existing interpretation text is not overwritten.

Fetch the current event version before an owner mutation. A 409 indicates that the event changed or is not writable; reload it and reconsider the decision rather than blindly replaying a stale request.

## Sources and evidence

Source references use `kind`, `reference`, and optional `label`. Supported kinds are conversation, document, task, URL, and memory. URLs require HTTP(S) without embedded credentials. References are not fetched. Memory links require access both when attached and when read later.

## Time and revision history

Reads update access metadata without incrementing the content version. Mutations retain prior snapshots. `as_of` answers what revision had been recorded at a specified instant while enforcing current permissions. This is not a full valid-time/recorded-time database.

Archive makes an event read-only and excludes it from default retrieval. Expiry and supersession hide it from active retrieval without deleting it. Use `include_archived` or `include_inactive` explicitly. Lifecycle updates replace both expiry and replacement values; null clears a value. Replacement cycles are rejected, and inaccessible successor IDs are hidden.

See the [generated request schemas](generated/schemas.md) for precise field constraints.
