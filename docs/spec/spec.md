# Tier 3 Specification (`SDD`) — Async Onboarding & Learning Knowledge Orchestration

**Source Blueprint:** [04_canvas_state.json](../blueprint/04_canvas_state.json) | [03_process_to_be.bpmn](../blueprint/03_process_to_be.bpmn)  
**Workflow Target:** `workflows/async_onboarding_orchestration.n8n.json`  
**Owner (`S31`):** Learning Enablement Lead (NovaCraft — simulated)

---

## 1. Functional Scope

This specification defines the Tier 3 executable configuration for NovaCraft's (hypothetical remote creative-operations company) **Async Onboarding & Learning Knowledge Orchestration** workflow (`75` events/month baseline, `110` peak):
1. Authenticated webhook intake (`HRIS` / `Notion` events) reading `$json.body.*`.
2. Deterministic `S39` input contract validation (per `event_type`) and PII stripping (`email`, `full_name`, `compensation`, `national ID / bank details`).
3. Deterministic `Sana LMS` role-to-course enrollment for `hire` / `role_change` using pseudonymous `employee_id` (never sent to `Claude`).
4. Fail-closed `S54` kill-switch (`ai_enabled == true`) gating only `Claude` drafting (deterministic enrollment still runs when `ai_enabled = false`).
5. `Claude` API (`claude-sonnet-5-5`) drafting for `Notion` knowledge updates and personalized onboarding nudges (with error boundary routing to Manual Fallback).
6. Sensitivity routing (`S63` HR/Policy/Compliance -> `HITL-2`; standard -> `HITL-1` blocking `Send-and-Wait` with `PT24H` SLA -> `S53` Lead escalation; `HITL-2` timeout -> Manual Fallback).
7. `Notion` publish (`POST /v1/pages` to `NOTION_LEARNING_DB_ID`) + `Slack` DM learner nudge (`slack_user_id`, Art. 50 disclosure, `hire`/`role_change` only) + `S37` decision log (aligned with ISO/IEC 42001 accountability principles).

---

## 2. Acceptance Criteria (Gherkin)

### Feature: `S39` Input Contract & PII Protection (Fail-Closed)
```gherkin
Scenario: Missing or invalid HRIS/Notion payload fails closed
  Given an incoming webhook payload at $json.body
  When event_type is not in ["hire", "role_change", "doc_update"]
    Or event_type is in ["hire", "role_change"] and (employee_id, slack_user_id, region, or valid ISO-8601 start_date is missing, or role_id is missing/"NaN"/not in Sana LMS roles)
    Or event_type is "doc_update" and (source_doc_id is missing or doc_tags is empty)
    Or Sana LMS returns no valid roles array (no hardcoded fallback)
  Then S39 validation returns s39_valid = false
    And the workflow routes immediately to Manual Fallback Queue (S54)
    And Claude API is NOT called
    And AI Enablement Specialist is notified within 4h SLA.

Scenario: Doc update skips Sana LMS enrollment and learner Slack nudge
  Given a valid doc_update payload with source_doc_id and doc_tags
  When S39 validation passes
  Then Sana LMS enrollment is skipped
    And the workflow proceeds to the S54 kill-switch and Claude drafting
    And after HITL approval, Notion is updated without sending a learner Slack DM.

Scenario: Structured PII is stripped and opaque IDs stay out of Claude
  Given a valid payload containing email, full_name, compensation, national ID / bank details, employee_id, and slack_user_id
  When the S39 sanitizer prepares the Claude prompt context
  Then email, full_name, compensation, and national ID / bank details are stripped
    And employee_id and slack_user_id are retained only for Sana LMS / Slack delivery and never sent to Claude
    And S62 regex/entity assertion (email, international phone, IBAN) confirms 0 PII leaks before HITL.
```

### Feature: `S54` Global Kill-Switch & LLM Error Fallback
```gherkin
Scenario: Kill-switch disabled (ai_enabled = false) still completes deterministic enrollment
  Given S39 validation passed for a hire or role_change event
  When environment flag AI_ENABLED is not "true"
  Then Sana LMS deterministic auto-enrollment still executes with employee_id
    And the workflow skips Claude API
    And routes only the AI drafting step to Manual Fallback Queue (S54) with 4h SLA.

Scenario: Claude API timeout or HTTP error
  Given ai_enabled is true and S39 passed
  When Claude API returns non-200 status or exceeds 30s timeout
  Then the error output branch catches the failure
    And routes the case to Manual Fallback Queue (S54) with case context and dynamic recipient.
```

### Feature: Blocking `HITL-1` (`PT24H` SLA) & `S53` Secondary Escalation
```gherkin
Scenario: Standard draft requires blocking HITL-1 approval
  Given Claude produced a schema-valid draft and S63 sensitivity is false
  When the workflow reaches HITL-1
  Then it executes a blocking Send-and-Wait Slack/Email approval request
    And waits up to PT24H (default state: PAUSE).

Scenario: HITL-1 timeout escalates to HITL-2 (S53), never silent rejection
  Given HITL-1 Send-and-Wait receives no response within 24h (data.approved is missing)
  When the timeout check evaluates missing data.approved
  Then the workflow escalates to Learning Enablement Lead (HITL-2 / S53, 12h SLA)
    And never routes to Audit: Log Rejection (S64) or auto-publishes.

Scenario: HITL-2 timeout routes to Manual Fallback, never silent rejection
  Given HITL-2 Send-and-Wait receives no response within 12h (data.approved is missing)
  When the timeout check evaluates missing data.approved
  Then the workflow routes to Manual Fallback Queue (S54/S39)
    And never routes to Audit: Log Rejection (S64).

Scenario: HITL-1 or HITL-2 approves draft
  Given the reviewer clicks Approve
  When the decision gateway evaluates Approved = true
  Then the workflow publishes the update to Notion (NOTION_LEARNING_DB_ID)
    And for hire/role_change events sends the Slack DM nudge to slack_user_id (with Art. 50 EU AI Act AI-assisted label)
    And writes an append-only record to the S37 decision log.
```
