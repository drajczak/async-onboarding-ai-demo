# Phase 0: AI Discovery & Pre-Implementation Audit

**Workflow Name:** `Async Onboarding & Learning Knowledge Orchestration`  
**Named Owner (`S31`):** Learning Enablement Lead (Business & AI Risk) + IT & Security Lead (Access & PII)  
**Industry:** Creative Operations / Enterprise SaaS & Services (NovaCraft — hypothetical remote company)  
**Deployment Stage:** `new design`  
**Complexity:** `hybrid team`  
**Layer Order Mode:** `safety-first`

> [!NOTE]
> Discovery baseline metrics (`75` monthly events, `140 h/month` effort, `65 EUR/h` / `95 EUR/h` rates) are simulated for a hypothetical global remote creative-operations company (**NovaCraft**, 700+ team members across 60+ countries) and async L&D benchmarks for this blueprint demo.

---

## 1. 12-Pillar AI Discovery Interview

| # | Pillar | Findings & Decisions |
|---|---|---|
| 1 | **Business Problem & Bottleneck** | Manual `Sana LMS` enrollments, `Slack` follow-ups, and ad-hoc `Notion` updates consume `140 h/month`. Async new hires miss milestones (`24%` overdue rate) and ask `22` repeat questions/month due to stale docs. |
| 2 | **Measurable KPIs** | **AS-IS:** `140 h/month` manual L&D ops; `24%` overdue rate; `22` stale-doc escalations/month. **TO-BE:** `91 h/month` capacity recovered (`65%` reduction); `<= 8%` overdue rate; `<= 5` stale-doc escalations/month. |
| 3 | **Data, Structure & APIs** | Sources: HRIS webhook (`role_id`, `department`, `start_date`, `region`), `Sana LMS` REST API (enrollments/completions), `Notion` API (pages/databases), `Slack` Events API. Missing `role_id` or `NaN` dates fail closed (`S39`). |
| 4 | **Volumes & Seasonality** | `75` events/month baseline (`30` new hires/role changes + `45` knowledge update triggers). Hiring peaks in Q1/Q3 reach `110` events/month. |
| 5 | **Error Tolerance & Cost** | Auto-publishing wrong policy or onboarding steps to `Notion`/`Sana LMS` erodes trust and creates compliance risk. Therefore, **zero auto-publishing** is permitted without `HITL` approval. |
| 6 | **Human-in-the-Loop (HITL)** | Blocking `HITL` (`userTask`, Send-and-Wait) required before publishing any `Claude`-drafted `Notion` update or custom learning nudge. Sensitive HR/legal docs require `HITL-2` (`Learning Enablement Lead`). |
| 7 | **Integrations & Protocols** | Event-driven orchestration (`Make` / `n8n`) connecting HRIS -> `Sana LMS` API -> `Notion` API -> `Slack` -> `Claude` API. All decisions logged in `S37` decision log. |
| 8 | **Legal, GDPR & EU AI Act** | **EU AI Act:** `minimal` risk — drafts learning content and enrollment nudges; no evaluation, monitoring, or decisions about workers (outside Annex III §4), with mandatory `HITL` and Art. 50 transparency label on AI-drafted learning nudges. **GDPR:** Structured PII (`email`, `full_name`, `compensation`, `national ID / bank details`) stripped/pseudonymized before `Claude` calls (`employee_id` and `slack_user_id` kept out of LLM context), plus unstructured text PII scanned via `S62` regex filter (email, international phone, IBAN). **ISO/IEC 42001:** Decision log `S37` is *aligned with* ISO/IEC 42001 accountability principles. |
| 9 | **Team Readiness** | Async-first team fluent in `Notion` and `Claude`. Main risk is skill atrophy in instructional design (`S14`), mitigated by keeping human ownership of curriculum strategy and final review. |
| 10 | **Architecture & Data Residency** | Cloud-native (`Claude` Enterprise / zero-data-retention API, EU/US GDPR-compliant DPAs for `Sana LMS`, `Notion`, `Slack`). |
| 11 | **Fail-Safe & Prompt Injection** | `S39` validates all inputs (`fail-closed`). `ai_enabled = false` kill-switch (`S54`) routes directly to manual queue. `Notion`/`Slack` text passed to `Claude` is delimited as untrusted data to block prompt injection. |
| 12 | **Ownership Model** | Business & Risk: `Learning Enablement Lead`. Daily Operations & HITL-1: `AI Enablement & Learning Specialist`. Technical Maintenance: `AI Enablement Specialist` + `IT Ops`. |

---

## 2. Feasibility & Impact Matrix

| Candidate Process | Business Impact | Technical Feasibility | Quadrant | Decision |
|---|---|---|---|---|
| **Async Onboarding & Learning Knowledge Orchestration** | High | High | `quick_win` | **Select for MVP** |
| Custom AI Video Avatar Course Generator | Medium | Low | `low_priority` | Defer |
| Full Autonomous Policy Rewriter (No HITL) | High | Low (Compliance) | `reject` | Reject |

---

## 3. 5-Level ROI Model (*McKinsey QuantumBlack*) & Budget

**Explicit Hourly Rates:**
- `AI Enablement & Learning Specialist` (Operator / HITL-1): **`65 EUR/h`**
- `Learning Enablement Lead` (Escalation Owner / HITL-2): **`95 EUR/h`**

| ROI Level | Metric | Baseline (AS-IS) | Target (TO-BE) |
|---|---|---|---|
| **5. Technical** | `S39` validation pass rate; `Claude` latency; hallucination/override rate | N/A (manual) | `>= 98%` schema pass; `< 15s` draft; `< 15%` HITL override |
| **4. Adoption** | Automated enrollment coverage; HITL review SLA adherence (`24h`) | `0%` automated | `>= 90%` standard roles; `>= 95%` SLA adherence |
| **3. Operational** | Manual L&D ops hours; overdue milestone rate; stale-doc escalations | `140 h/mo`; `24%`; `22/mo` | `49 h/mo` (`91 h/mo` recovered); `<= 8%`; `<= 5/mo` |
| **2. Strategic** | New-hire 30-day ramp satisfaction (eNPS); knowledge trust score | `72%` ramp score | `>= 88%` ramp score |
| **1. Financial** | **Capacity recovered** (simulated, non-cash) | `0 EUR` | **`91 h/mo`** capacity (`5,915 EUR/mo` eq. at `65 EUR/h`) |

**CapEx & OpEx Breakdown:**
- **CapEx (`160 h` @ `80 EUR/h` blended = `12,800 EUR`):**
  - Discovery & BPMN 2.0 (`24 h` = `1,920 EUR`)
  - `Sana LMS`, `Notion`, `Slack`, HRIS integrations (`56 h` = `4,480 EUR`)
  - `Claude` prompting & deterministic `S39` contract (`32 h` = `2,560 EUR`)
  - `HITL` Send-and-Wait, `S53` SLA timers & `S54` fallback (`24 h` = `1,920 EUR`)
  - End-to-end testing, security audit & documentation (`24 h` = `1,920 EUR`)
- **Monthly OpEx (`290 EUR/month`):** `Claude` API (`140 EUR`) + Automation runner (`100 EUR`) + Audit logging (`50 EUR`).
- **Payback Period (simulated capacity value):** `~2.3 months` factoring `91 h/month` recovered team capacity (`5,915 EUR/mo` equivalent minus `290 EUR/mo` OpEx = `5,625 EUR/mo` net capacity value against `12,800 EUR` CapEx). *Capacity recovered is never booked as hard cash.*
