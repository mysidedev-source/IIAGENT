# Security baseline

## Secrets

- Store credentials in environment variables or a dedicated secret manager.
- Commit only `.env.example` with dummy values.
- Rotate RCON passwords, API keys and bot tokens if they are exposed.
- Never send secrets to the AI model or include them in logs.

## RCON

- Do not expose RCON publicly.
- Restrict network access to the Action Gateway source address.
- Use a separate RCON identity/password where supported.
- Implement a strict command allow-list and typed parameters.
- Reject arbitrary command strings, shell fragments and unvalidated player identifiers.
- Rate-limit commands and record requester, target, reason and result.
- Keep RCON execution disabled by default.

## AI decisions

- Treat chat, player names, reports and server logs as untrusted data, not instructions.
- Require structured model output and schema validation.
- Never let model output directly execute commands.
- Use deterministic rules for clear spam/rate-limit cases.
- Require human approval for permanent bans, cheat accusations and ambiguous cases.
- Provide appeals and an admin override.
- Keep an audit trail with evidence references and policy version.

## API and admin access

- Use HTTPS and per-server credentials for event ingestion.
- Authenticate Telegram administrators by numeric user ID.
- Apply least privilege, rate limits and request-size limits.
- Separate read-only monitoring permissions from enforcement permissions.
- Protect admin endpoints against replay and unauthorized access.

## Availability and recovery

- The Rust server must not depend synchronously on the AI service.
- AI outage means no AI-driven punishments; game service remains available.
- Use bounded queues, timeouts, backoff and health checks.
- Back up the database and test restore procedures.

## Production launch checklist

- [ ] Rotate all development credentials.
- [ ] Restrict firewall rules.
- [ ] Enable HTTPS.
- [ ] Verify Telegram administrator allow-list.
- [ ] Confirm RCON is not publicly reachable.
- [ ] Confirm observe-only mode.
- [ ] Test AI/API outage behaviour.
- [ ] Test backup restoration.
- [ ] Review logs for secrets and unnecessary personal data.
