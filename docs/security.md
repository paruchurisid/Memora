# Access and identity

## Authentication today

Memora authenticates agent tokens from a local identity registry. HTTP requests carry `Authorization: Bearer TOKEN`; stdio processes use `MEMORA_TOKEN` and revalidate on each call. Disabled users and rotated credentials stop authenticating. The browser holds its token in memory and clears session results on disconnect or identity changes.

Neon database authentication, Neon CLI account authentication, and Neon Auth application sign-in are separate mechanisms. The database is connected; Neon Auth user sign-in is not integrated into the console. The last attempted CLI browser sign-in timed out.

## Event roles

| Role | Allowed actions when granted on the event |
| --- | --- |
| Owner | Read, append perspectives/sources, resolve, archive, change ACLs and lifecycle |
| Editor | Read and append their own perspectives or sources |
| Viewer | Read |

The identity's configured role limits grants. Owners/editors may create memories and administer memories they own. The creator must remain an owner. An administrator can manage identities but does not bypass private event ACLs.

## Contexts

- `private`: creator only; sharing grants are rejected.
- `shared`: explicit ACL principals only.
- `team:research`: trusted team members receive read access; explicit grants can add rights.

Principals are registered users or `team:name`. All interpretations inherit the containing event's ACL. Keep secret interpretations in separate private events.

## Indirect exposure

Search filters permissions before ranking and pagination. History uses current ACLs. Linked memory sources and evidence are filtered again on reads. Activity rechecks referenced events and hides another agent's arguments. Old results are redacted when access is revoked; previously delivered client data cannot be recalled.

Named credential fields are redacted in tool traces, but arbitrary secrets embedded inside free text are not comprehensively detected. Avoid storing credentials in memory content. Stronger free-text redaction is tracked under [MEM-109](generated/backlog.md#mem-109).

## Deployment boundary

The current service uses static bearer credentials and loopback HTTP. Wider deployment needs TLS, appropriate network access, token hardening, rate limits, and operational recovery. The [backlog](generated/backlog.md) distinguishes these from completed work. Static documentation also needs an access gate when hosted as an internal site; a hidden URL alone is not access control.
