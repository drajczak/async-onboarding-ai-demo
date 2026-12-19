# Tier 3 Implementation Plan (`SDD`)

**Spec:** [spec.md](spec.md) | **Workflow:** [async_onboarding_orchestration.n8n.json](../../workflows/async_onboarding_orchestration.n8n.json)

---

## 1. Target Stack & Integrations

| Layer | Component | Purpose |
|---|---|---|
| Orchestrator | `n8n` (self-hosted or Cloud, exportable to `Make`) | Event routing, `S39` Code validation, `Send-and-Wait` HITL, error boundaries |
| LLM | Anthropic `Claude` API (`claude-sonnet-5-5`) | Knowledge-gap detection, `Notion` draft generation, `Slack` nudge drafting |
| LMS | `Sana LMS` REST API | Deterministic role-to-course enrollment & completion lookup |
| Knowledge Base | `Notion` API | Read existing SOPs, create draft updates (publish only after `HITL`) |
| Comms & HITL | `Slack` API (`sendAndWait` / interactive blocks) + Email fallback | Blocking `HITL-1`/`HITL-2` approvals, `S53` escalations, learner nudges |
| Audit Log | `S37` Append-Only Store (Postgres / Notion Audit DB) | Decision trail aligned with ISO/IEC 42001 accountability principles |

---

## 2. Security & Reliability Patterns Enforced

1. **Authenticated Webhook Entry:** `Webhook` node uses `headerAuth` (`X-Webhook-Signature` / Bearer token) and reads strictly from `$json.body.*`.
2. **Untrusted Input Delimitation:** Any `Notion` or `Slack` text passed to `Claude` is wrapped in explicit `<untrusted_context>...</untrusted_context>` XML delimiters with system instructions to ignore embedded directives (prompt injection defense).
3. **`alwaysOutputData: true` & Fail-Closed Roles:** Applied on `Sana LMS` role-dictionary lookup so missing/empty `roles` arrays cause `S39` to fail closed (`s39_valid = false`) with zero hardcoded fallback roles.
4. **Blocking `Send-and-Wait` & Timeout Routing:** `HITL-1` and `HITL-2` use `sendAndWait` (`limitWaitTime` = `24h` for `HITL-1`, `12h` for `HITL-2`). On timeout, n8n continues on `main` with `data.approved` missing; explicit `IF` nodes route `HITL-1` timeouts to `S53` Lead escalation and `HITL-2` timeouts to Manual Fallback (never to `Audit: Log Rejection (S64)`).
5. **Safe JSON Serialization:** `Claude` (`claude-sonnet-5-5`), `Notion` (`POST /v1/pages` with `Notion-Version: 2022-06-28`), `Sana LMS`, and `Audit` payloads are built via `JSON.stringify` instead of raw string interpolation.
6. **Non-Overlapping Canvas:** All `n8n` nodes and `Sticky Notes` are placed on a clean grid with `>= 240px` horizontal spacing and `>= 180px` vertical spacing.

---

## 3. Environment Variables Required

| Variable | Description |
|---|---|
| `AI_ENABLED` | Global kill-switch (`"true"` or `"false"`, defaults fail-closed) |
| `ANTHROPIC_API_KEY` | Claude API key (zero-data-retention tier recommended) |
| `SANA_LMS_API_KEY` | Scoped Sana LMS key (enrollments & completions only) |
| `NOTION_TOKEN` | Scoped Notion integration token (Learning Enablement workspace) |
| `NOTION_LEARNING_DB_ID` | Target Notion Learning database ID for `POST /v1/pages` |
| `SLACK_BOT_TOKEN` | Slack bot token for `sendAndWait` approvals and learner DMs (`slack_user_id`) |
| `ESCALATION_LEAD_EMAIL` | Secondary escalation recipient (`S53` / `S63`) |
| `FALLBACK_OPS_EMAIL` | Primary operator recipient (`AI Enablement Specialist`) |
