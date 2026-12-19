# Baseline Record — Async Onboarding & Learning Knowledge Orchestration

**Date:** 2026-12-12  
**Workflow:** `Async Onboarding & Learning Knowledge Orchestration`  
**Owner (`S31`):** Learning Enablement Lead (NovaCraft — simulated)  
**Stage:** `new design` | **EU AI Act:** `minimal` | **Autonomy (`S4`):** `human_in_the_loop`

## 1. Baseline Metrics (AS-IS) vs Targets (TO-BE)

| Metric | AS-IS Baseline | TO-BE Target | Measurement Source |
|---|---|---|---|
| Monthly workflow volume | `75` events/mo (`30` hires + `45` doc triggers; peak `110`) | `75` events/mo (peak `110`) | HRIS + Notion triggers |
| Manual L&D ops effort | `140 h/month` | `49 h/month` (**`91 h/month` capacity recovered**) | Time tracking / automation logs |
| Overdue onboarding milestones | `24%` (`18/75` events) | `<= 8%` | `Sana LMS` completion API |
| Stale-doc Slack escalations | `22` escalations/month | `<= 5` escalations/month | `Slack` L&D channel tags |
| First-pass HITL approval rate | N/A | `>= 85%` (drift alert `< 75%`) | `S37` decision log |
| New-hire 30-day ramp score | `72%` | `>= 88%` | Onboarding survey |

## 2. Financial & Rate Assumptions

- **Operator Rate (`AI Enablement & Learning Specialist`):** `65 EUR/h`
- **Escalation Owner Rate (`Learning Enablement Lead`):** `95 EUR/h`
- **CapEx:** `160 h` × `80 EUR/h` blended = **`12,800 EUR`**
- **OpEx:** **`290 EUR/month`** (`Claude` API `140 EUR` + runner `100 EUR` + logging `50 EUR`)
- **Capacity Recovered (simulated, non-cash):** `91 h/month` (`5,915 EUR/month` equivalent at `65 EUR/h`; `5,625 EUR/month` net after `290 EUR/month` OpEx)
- **Payback (simulated capacity value):** `~2.3 months` (`12,800 EUR / 5,625 EUR/mo`)

## 3. Simulation & Scope Notes

- All baseline volumes, hours, and rates are simulated for demo purposes modeling a hypothetical remote creative-operations company (700+ team members across 60+ countries) and remote L&D benchmarks.
- `S37` decision log is designed to be *aligned with* ISO/IEC 42001 accountability principles.
