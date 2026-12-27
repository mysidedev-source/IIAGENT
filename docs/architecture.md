# NorthGuard AI — Architecture

## 1. Deployment topology

Run the Rust dedicated server and NorthGuard AI on separate machines/services.

```text
Rust Dedicated Server
  └─ Carbon plugin (C#)
       └─ authenticated outbound HTTPS events
            └─ NorthGuard API (FastAPI)
                 ├─ Event validation and deduplication
                 ├─ Rule engine
                 ├─ AI classification adapter
                 ├─ Moderation policy engine
                 ├─ Audit log (PostgreSQL)
                 ├─ Queue/cache (Redis)
                 ├─ Monitoring collectors
                 └─ Telegram notification worker

NorthGuard API
  └─ Action Gateway (separate process)
       └─ restricted RCON connection
```

The game server must continue operating if NorthGuard, the AI provider, Redis, or Telegram is unavailable.

## 2. Trust boundaries

1. Game server events are untrusted input. Validate payload size, schema, timestamps and identifiers.
2. AI output is untrusted advice. Validate against a strict schema and policy engine.
3. The Action Gateway is the only component allowed to hold RCON credentials.
4. The AI model never receives RCON credentials and cannot construct arbitrary console commands.
5. Telegram commands require an allow-listed administrator identity and explicit authorization.

## 3. Event flow

1. Carbon plugin emits a minimal event (chat, connect/disconnect, report, plugin health).
2. Backend authenticates the source, validates and deduplicates the event.
3. Rule engine applies deterministic checks.
4. Clear low-risk cases can be handled by deterministic policy.
5. Ambiguous cases are sent to the AI adapter with only necessary context.
6. Policy engine combines rule results, AI assessment, history and confidence.
7. Decision and evidence are written to the audit log.
8. Permitted action is sent to Action Gateway; otherwise the case is queued for an admin.
9. Telegram receives a concise alert when appropriate.

## 4. Moderation modes

- `observe_only`: record and alert; do not punish. This is the initial mode.
- `assist`: propose an action for an admin to approve.
- `autonomous_low_risk`: allow only explicitly configured low-risk actions such as rate-limited chat mute for repeated, clearly detected spam.
- Permanent bans, cheat bans and ambiguous cases always require human approval.

## 5. Suggested service interfaces

- `POST /v1/events`: authenticated event ingestion.
- `POST /v1/reports`: report submission.
- `GET /v1/health`: liveness/readiness.
- `GET /v1/admin/cases`: authenticated case list.
- `POST /v1/admin/cases/{id}/decision`: authenticated human decision.
- Internal Action Gateway API: allow-listed action identifiers only, never raw console strings.

## 6. Data model (initial)

- `servers`: configured game servers and integration status.
- `players`: server-scoped Steam identifiers and display names.
- `events`: normalized, timestamped source events.
- `cases`: moderation/report investigations.
- `evidence`: references and hashes for supporting evidence.
- `sanctions`: action, duration, reason, actor and expiry.
- `audit_log`: append-only record of automated and human decisions.
- `service_health`: component heartbeat and health snapshots.

Retention periods and privacy requirements must be configured before production use.

## 7. Reliability

- Queue events so temporary AI/API outages do not block game events.
- Use idempotency keys to prevent duplicate sanctions.
- Apply timeouts, retries with backoff and circuit breakers.
- Fail closed for AI-driven punishment when dependencies are unavailable.
- Keep a local bounded buffer in the Carbon plugin for short backend outages.
- Back up PostgreSQL and test restoration.
- Alert on stale event ingestion, queue growth and missing heartbeats.

## 8. Implementation order

Build and test the event ingestion and audit trail before connecting RCON. Keep all enforcement disabled until observe-only results have been reviewed on a private test server.
