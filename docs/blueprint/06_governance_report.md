# Governance Report — Async Onboarding & Learning Knowledge Orchestration

**Named Owner:** Learning Enablement Lead (NovaCraft — simulated)  
**Industry:** Creative Operations / Enterprise SaaS & Services (NovaCraft — hypothetical remote company)  
**Deployment Stage:** `new design` | **Complexity:** `hybrid team`  
**EU AI Act Risk:** `minimal` | **Autonomy (S4):** `human_in_the_loop`

---

## 1. Executive Summary

This project streamlines async onboarding and knowledge base maintenance for the Learning Enablement and Transformation team at a hypothetical global remote creative-operations company (**NovaCraft**, 700+ team members across 60+ countries). The system combines deterministic automation (`Sana LMS`, `Slack`, `HRIS`) with `Claude`-generated drafts for `Notion`, enforced by a mandatory `HITL` (*Human-in-the-Loop*) gate. Deployment recovers **`91 h/mo`** of team capacity (*capacity recovered*, simulated reduction from `140 h/mo` to `49 h/mo`) on a **`12,800 EUR` CapEx** (`160 h`) and **`290 EUR/mo` OpEx**.

## 2. Discovery & Audit Summary (12 Pillars)

- **Volume & Data:** `75` events/month (`30` new hires/role changes + `45` knowledge updates; Q1/Q3 peaks up to `110/mo`). Inputs from `HRIS`, `Sana LMS`, `Notion`, and `Slack` are validated against the `S39` contract (*fail-closed*).
- **GDPR / PII:** Personal fields (`email`, `full_name`, `compensation`, `national ID / bank details`) are stripped or pseudonymized before calling the `Claude` API (`employee_id` and `slack_user_id` never enter the LLM context).
- **EU AI Act & ISO/IEC 42001:** Classified as **`minimal` risk** (internal B2B tool with mandatory `HITL` and an Art. 50 transparency label on employee-facing AI-drafted content). Decision log `S37` is *aligned with ISO/IEC 42001 accountability principles*.

## 3. Process Architecture: AS-IS vs TO-BE (BPMN 2.0)

- **AS-IS ([02_process_as_is.bpmn](02_process_as_is.bpmn)):** Manual role checks across Slack/HRIS, manual `Sana LMS` enrollments, manual hunting for stale `Notion` pages, and manual nudges (`24%` overdue rate, `22` repeat escalations/mo).
- **TO-BE ([03_process_to_be.bpmn](03_process_to_be.bpmn)):** Separated into 4 swimlanes in the NovaCraft pool:
  1. `AI Enablement Specialist (HITL-1)` — approves drafts (`Send-and-Wait`, `PT24H` timer) and handles the `Manual Fallback` queue.
  2. `Learning Enablement Lead (HITL-2 / S53)` — handles escalations after `24h` SLA breach (`S53`) and reviews sensitive documents (`S63`).
  3. `AI Agent (Claude)` — analyzes documentation gaps and prepares `Notion`/`Slack` drafts with a typed error boundary (`Boundary_LLM_Error`).
  4. `Automation & Systems` — enforces `S39` validation, `ai_enabled` kill-switch (`S54`), deterministic `Sana LMS` enrollments, post-`HITL` publishing, and `S37` logging.

```mermaid
flowchart LR
    A["HRIS / Notion Event"] --> B["S39 Validate & Strip PII"]
    B -->|"Invalid (fail-closed)"| M["Manual Fallback (S54)"]
    B -->|"Valid: hire / role_change"| E["Auto-Enroll Sana LMS"]
    B -->|"Valid: doc_update"| K{"ai_enabled == true? (S54)"}
    E --> K
    K -->|"No: skip AI drafting only"| M
    K -->|"Yes"| C["Claude: Draft Notion + Nudge"]
    C -->|"LLM error / timeout"| M
    C --> V{"S62 PII & schema OK?"}
    V -->|"No"| M
    V -->|"Yes"| G{"Sensitive doc? (S63)"}
    G -->|"Yes"| L2["HITL-2: Lead Review (12h)"]
    G -->|"No"| L1["HITL-1: Specialist (24h)"]
    L1 -->|"Timeout (S53)"| L2
    L1 -->|"Approved"| P["Publish to Notion"]
    L1 -->|"Rejected"| R["Log Rejection (S64)"]
    L2 -->|"Timeout"| M
    L2 -->|"Approved"| P
    L2 -->|"Rejected"| R
    P --> N{"hire / role_change?"}
    N -->|"Yes"| D["Slack DM Learner Nudge (Art. 50)"]
    N -->|"No (doc_update)"| S37["Write S37 Decision Log"]
    D --> S37
```

## 4. Tier 1 — Foundation: S1 Source (Mandate & Human Foundation)

- **S11 Intent:** Automate `Sana LMS` enrollments, nudges, and `Notion` knowledge drafts while keeping humans in full control of publishing.
- **S12–S13 Human Capabilities:** Shifts the Specialist from manual administration (`140 h/mo`) to learning path design, `Claude` prototyping, and exception curation.
- **S14 Skill-Atrophy Protection:** Mandatory human-authored learning objectives before using `Claude`, plus weekly blind spot-checks of 5 random `Notion` pages.

## 5. S2 Success (Measurable Outcomes & Quality)

- **S21 Outcome:** Timely Day-1 onboarding and a trusted `Notion` knowledge base without manual spreadsheet tracking.
- **S22 Audience:** New hires (knowledge consumers), `AI Enablement Specialist` (HITL-1), `Learning Enablement Lead` (HITL-2).
- **S24 Good/Bad Examples:** Good = `Sana LMS` enrollment within `15 min`, `Notion` draft with sources and `0` PII approved within `24h`. Bad = auto-publishing without approval or wrong `role_id`.
- **S25 Net Business Target:** `91 h/mo` capacity recovered (simulated), overdue rate cut from `24%` to `<= 8%`, repeat escalations cut from `22/mo` to `<= 5/mo`.

## 6. S3 Safety (Boundaries, Permissions & Accountability)

- **S31 Named Owner:** `Learning Enablement Lead (NovaCraft — simulated)` (+ `IT & Security Lead` for PII/access).
- **S32 Hard Constraints:** No auto-publishing without `HITL`, no PII sent to `Claude`, no HR policy changes without `HITL-2`, no silent drops on SLA timeouts.
- **S33 Safety Bar:** `0` unauthorized publishes, `100%` PII masking, `< 2%` `S39` schema errors.
- **S36 Technical Gates vs HITL:** Code enforces `S39`, PII stripping, `ai_enabled`, and JSON schema; humans approve content (`HITL-1`/`HITL-2`).
- **S38 Least Privilege & S39 Input Contract:** Minimal API scopes; missing or invalid fields (`NaN`, unknown `role_id`) halt the flow (`PAUSE`) and route to `Manual Fallback`.
- **S3A Retirement Criteria:** Rebuild or retire if `HITL-1` approval drops below `< 70%` for `14` days, an API change breaks `> 20%` of syncs, or `1` unauthorized publish occurs.

## 7. S4 Steering (Decision Rights & Autonomy Matrix)

- **Autonomy Level:** `human_in_the_loop`.
- **S41 Decision Rights:** Autonomous = `S39` validation, standard `Sana LMS` enrollment, deterministic nudges. `HITL-1` required = publishing `Notion` drafts and personalized messages. `HITL-2` escalation = `24h` timeout (`S53`) and `S63` sensitive documents.
- **S42 Dependencies:** Upstream = `HRIS` webhook, `Sana LMS` role map, `Notion` API. Downstream = 30-day new-hire readiness, `Sana LMS` reporting, trust in `Notion`.

## 8. S5 Switch (Exceptions, Escalations & Manual Fallback)

- **S51 Trigger & SLA Table:** `S39` error (`4h`), `Claude` error `> 30s` (`4h`), `HITL-1` timeout `PT24H` -> `S53` escalation (`12h`), `S63` sensitive document (`24h`).
- **S52 Default State:** `PAUSE` (*fail-closed* awaiting human review).
- **S53 Secondary Escalation:** After `PT24H` with no `HITL-1` response, the `boundaryEvent` timer routes the task to `Learning Enablement Lead` (`12h` SLA; `People Ops Backup` if OOO).
- **S54 Manual Fallback:** Setting `ai_enabled = false` immediately disables `Claude` and routes handling to the manual queue in `Notion` (`4h` SLA).

## 9. S6 Sharpen (Drift Control & Human Layer Index)

- **S61–S63:** Weekly review of `5` samples, JSON/PII assertions before `HITL-1`, mandatory `HITL-2` review for HR/Compliance policies.
- **S64–S65:** Bi-weekly retrospective (*"Solve for N, Not for 1"*). Drift alert threshold: `HITL-1` approval dropping below `75%` (`7`-day window, `>= 85%` baseline) or `> 3` overrides per week.
- **S66–S68:** Track `Human Layer Index` (strategic vs admin work share) alongside `5` governance metrics and the `S25` business target.

## 10. Checkpoint Results: DR (5) & CC (9)

Deterministic validator `validate_canvas.py --dir docs/blueprint` passed with **`OVERALL: PASS (errors=0, warnings=1)`**:
- **Deployment Readiness (`DR`, 5/5 PASS):** `DR-1` Foundation & Intent, `DR-2` Named Accountability, `DR-3` Safety & Access Scope, `DR-4` Exception & Manual Fallback, `DR-5` Drift & Outcome Monitoring.
- **Cross-Layer Consistency (`CC`, 9/9 PASS):** `CC-1` through `CC-9` passed 100%, including BPMN 2.0 + BPMNDI integrity (`CC-8`) and HITL/exception alignment (`CC-9`).
- **Validator Warning Verification (`[WARN] 3 userTasks share <=1 human lane`):** Manually verified in `03_process_to_be.bpmn` — human roles are properly separated into two distinct lanes (`Lane_Specialist_TOBE` for `HITL-1` and `Manual Fallback`, and `Lane_Lead_TOBE` for `HITL-2 / S53`). The warning stems from a script heuristic, not a model defect.

## 11. ROI Model (*McKinsey QuantumBlack*) & Budget

- **Explicit Rates:** `AI Enablement Specialist = 65 EUR/h`, `Learning Enablement Lead = 95 EUR/h`.
- **CapEx:** `160 h` × `80 EUR/h` = **`12,800 EUR`**. **OpEx:** **`290 EUR/mo`**
- **Capacity Recovered (simulated, non-cash):** `91 h/mo` (`5,915 EUR/mo` gross equivalent; `5,625 EUR/mo` net after OpEx; capacity payback: `~2.3 months`).

## 12. Bridge to Tier 3 (Configuration) — Spec-Driven Development (`SDD`) Guidelines

After passing Phase 3 (`validate_canvas.py`) and Phase 3.5 (Red-Team Audit) gates:
1. Prepare `spec.md` with Gherkin acceptance criteria for `S39`, `HITL-1` (`PT24H`), `S53`, and `S54`.
2. Prepare `plan.md` for `Make`/`n8n` + `Sana LMS` + `Notion` + `Slack` + `Claude` API integration (with `alwaysOutputData` and blocking `Send-and-Wait`).
3. **Last Human Decision:** Sign-off by `Learning Enablement Lead` before proceeding to Tier 3 implementation.
