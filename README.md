# NorthGuard AI

Autonomous moderation and server-operations assistant for Rust game servers.

> Initial target: TYUMEN NORTH — Rust X2.

## Project status

**Phase:** architecture and MVP scaffolding.

NorthGuard AI is designed as a separate service from the Rust game server. A failure of the AI service must not interrupt gameplay.

## Core principles

- Deterministic rules handle clear, low-risk violations first.
- AI is used for contextual classification and summarisation, not unrestricted command execution.
- Every moderation decision is auditable and includes evidence.
- RCON access is isolated behind an allow-listed Action Gateway.
- Permanent bans and cheat accusations require human review.
- If the AI/API is unavailable, AI-driven punishments fail closed; the game server keeps running.
- Secrets are never committed to Git.

## Planned components

| Component | Responsibility |
|---|---|
| Carbon plugin (C#) | Collect approved game events and expose moderation hooks |
| Backend (Python/FastAPI) | Ingest events, coordinate workflows and expose admin API |
| AI engine | Classify ambiguous chat/reports and produce structured assessments |
| Moderation | Rules, thresholds, sanctions, appeals and audit trail |
| Anti-cheat adapter | Ingest signals from approved anti-cheat tools; never infer cheats from chat alone |
| Server monitoring | Health, resource use, player count and plugin status |
| RCON Gateway | Execute a strict allow-list of validated commands |
| Telegram bot | Owner alerts and authenticated admin controls |
| PostgreSQL / Redis | Durable records and event queue/cache |

## Initial repository layout

```text
backend/          FastAPI application
ai_engine/        Structured AI classification
carbon_plugin/    Rust Carbon plugin (C#)
moderation/       Rules and sanction policy
anti_cheat/       Anti-cheat event adapters
monitoring/       Health and metrics
rcon_gateway/     Restricted RCON command service
telegram_bot/     Owner/admin interface
database/         Migrations and schema
tests/            Unit and integration tests
docker/           Local development services
docs/             Architecture, security and operations
```

## MVP milestones

1. Repository scaffolding, configuration and security baseline.
2. Event ingestion API and persistent audit log.
3. Carbon plugin prototype for chat/player events.
4. Rule-based chat moderation in **observe-only** mode.
5. AI-assisted review for ambiguous cases.
6. Telegram alerts and report workflow.
7. Monitoring and health checks.
8. Restricted RCON gateway, initially disabled.
9. Closed-server tests and staged activation.

## Safety defaults

- Default mode: `observe_only=true`.
- Automatic permanent bans: disabled.
- Automatic cheat bans: disabled.
- RCON command execution: disabled until explicitly configured.
- Admin actions require authentication and are audited.
- Rate limits and per-player/per-server action caps are mandatory.

## Development

See [docs/architecture.md](docs/architecture.md) and [docs/security.md](docs/security.md).

Do not put real API keys, RCON passwords, bot tokens, player personal data, or production logs in this repository.
