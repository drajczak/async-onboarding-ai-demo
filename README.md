> Simulated demo for a hypothetical global remote creative-operations company (**NovaCraft**). All metrics, company profiles, and data are simulated.

# Async Onboarding AI Implementation Demo

Pre-implementation AI blueprint and automation demo for a hypothetical remote creative-operations company (**NovaCraft**, 700+ team members across 60+ countries, async-first), tailored to a **Learning Enablement and Transformation team** (**AI Enablement and Learning Specialist** profile) and built with the `ai-implementation-blueprint` protocol (*adapted from Pascal Bornet's 6S & 3-tier model: Foundation -> Design -> Configuration*).

## Target Process

**Async Onboarding & Learning Knowledge Orchestration** (`Claude` + `Notion` + `Sana LMS` + `Slack` + `Make/n8n`):
- Deterministic HRIS/intake validation (`S39` fail-closed) and `Sana LMS` enrollment.
- `Claude`-assisted knowledge gap detection and draft updates for `Notion` and async onboarding nudges.
- Blocking Human-in-the-Loop (`HITL`) approval with `24h` SLA timer escalation (`S53`) and fail-closed manual fallback (`S54`).

## Repository Structure

- [docs/research/company-domain-research.md](docs/research/company-domain-research.md) — Hypothetical company profile, Learning Enablement role analysis, and candidate process selection.
- [docs/blueprint/01_discovery_and_audit.md](docs/blueprint/01_discovery_and_audit.md) — Phase 0: 12-Pillar AI Discovery, EU AI Act & ISO/IEC 42001 alignment, and 5-level ROI model (*McKinsey QuantumBlack*).
- [docs/blueprint/02_process_as_is.bpmn](docs/blueprint/02_process_as_is.bpmn) — Phase 1: AS-IS BPMN 2.0 + BPMNDI process map.
- [docs/blueprint/03_process_to_be.bpmn](docs/blueprint/03_process_to_be.bpmn) — Phase 1: TO-BE BPMN 2.0 + BPMNDI process map with separated human roles, AI Agent, and Systems lanes.
- [docs/blueprint/04_canvas_state.json](docs/blueprint/04_canvas_state.json) — Phase 2: Complete 6S Orchestration Design Canvas (`33` fields `S11–S68` + `autonomy_level`).
- [docs/blueprint/05_baseline_record.md](docs/blueprint/05_baseline_record.md) — Phase 2/3: Baseline metrics, assumptions, and audit trail.
- [docs/blueprint/06_governance_report.md](docs/blueprint/06_governance_report.md) — Phase 3: Full governance report, DR (5) & CC (9) results, and Tier 3 SDD bridge.
- [docs/spec/spec.md](docs/spec/spec.md) — Tier 3: Spec-Driven Development (`SDD`) Gherkin acceptance criteria.
- [docs/spec/plan.md](docs/spec/plan.md) — Tier 3: Technical implementation plan, security controls, and env vars.
- [workflows/async_onboarding_orchestration.n8n.json](workflows/async_onboarding_orchestration.n8n.json) — Tier 3: Executable n8n workflow (`25` functional nodes + `2` sticky notes; `S39`, `S54`, `Claude`, `Sana LMS`, `Notion`, `Send-and-Wait` HITL).

## Workflow Preview (n8n)

**Part 1 — Intake, S39 Fail-Closed Gate & S54 Kill-Switch**
![n8n Workflow Part 1: Intake and S39](docs/assets/n8n_workflow_part1_intake.jpg)

**Part 2 — Claude Drafting, Blocking HITL-1/2 & S53 Escalation**
![n8n Workflow Part 2: AI Drafting and HITL](docs/assets/n8n_workflow_part2_hitl.jpg)

## How to Import / Configure

1. **Inspect BPMN 2.0 Diagrams:** Open [02_process_as_is.bpmn](docs/blueprint/02_process_as_is.bpmn) and [03_process_to_be.bpmn](docs/blueprint/03_process_to_be.bpmn) in [bpmn.io](https://demo.bpmn.io/) or Camunda Modeler to inspect pools, lanes, typed boundary events, and `BPMNDI` layouts.
2. **Validate the Blueprint:** Run `validate_canvas.py` (requires Python 3.9+):
   ```bash
   python3 scripts/validate_canvas.py \
     --dir docs/blueprint \
     --n8n workflows/async_onboarding_orchestration.n8n.json
   ```
3. **Prepare Tier 3 Environment (after Last Human Decision sign-off):** Configure `ANTHROPIC_API_KEY` (Claude), `NOTION_TOKEN`, `NOTION_LEARNING_DB_ID`, `SANA_LMS_API_KEY`, `SLACK_BOT_TOKEN`, and the `AI_ENABLED=true` kill-switch flag in your automation runner (`Make` / `n8n`).

## Validation

Run the deterministic blueprint validator:

```bash
python3 scripts/validate_canvas.py \
  --dir docs/blueprint \
  --n8n workflows/async_onboarding_orchestration.n8n.json
```

## Known Limitations

- Discovery metrics (`75` monthly events, `140 h/month` baseline, `65 EUR/h` / `95 EUR/h` rates) are simulated from a hypothetical global remote creative-operations profile (700+ team members across 60+ countries) and L&D benchmarks for demo purposes.
- `workflows/async_onboarding_orchestration.n8n.json` uses placeholder internal audit URLs (`audit.novacraft.internal`) and channel IDs (`C_LEARNING_HITL1`, `C_LEARNING_LEAD_S53`) that must be bound to live credentials before production import.

## Author & License

- **Author:** Dominik Rajczak
- **License:** All rights reserved. Shared publicly as a portfolio & architecture demo; not for reuse without permission.
