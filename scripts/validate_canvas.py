#!/usr/bin/env python3
"""Deterministic blueprint & n8n cross-layer validator (5 DR + 9 CC checks)."""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

ALLOWED_CLAUDE_MODELS = {"claude-sonnet-5-5"}

REQUIRED_6S_FIELDS: Dict[str, List[str]] = {
    "S1_source": ["S11_intent", "S12_core_value", "S13_human_team", "S14_atrophy_risks"],
    "S2_success": ["S21_outcome", "S22_audience", "S23_context", "S24_quality_bar", "S25_business_target"],
    "S3_safety": [
        "S31_named_owner",
        "S32_constraints",
        "S33_safety_bar",
        "S34_validation_checklist",
        "S35_explainability",
        "S36_tech_vs_human_gate",
        "S37_decision_log",
        "S38_access_scope",
        "S39_input_contract",
        "S3A_retirement_criteria",
    ],
    "S4_steering": ["S41_decision_rights", "S42_dependencies", "autonomy_level"],
    "S5_switch": ["S51_exception_table", "S52_default_state", "S53_secondary_escalation", "S54_manual_fallback"],
    "S6_sharpen": [
        "S61_spot_check",
        "S62_automated_validation",
        "S63_expert_review",
        "S64_post_incident",
        "S65_drift_monitor",
        "S66_human_layer_index",
        "S67_governance_metrics",
        "S68_business_indicator",
    ],
}

BPMN_NS = {
    "bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL",
    "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI",
}


def is_non_empty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip() != ""
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def collect_s_codes(canvas: Dict[str, Any]) -> Set[str]:
    codes: Set[str] = set()
    layers = canvas.get("layers_6s", {})
    for layer in layers.values():
        if isinstance(layer, dict):
            for key in layer:
                m = re.match(r"^(S\d[0-9A-Z])_", key)
                if m:
                    codes.add(m.group(1))
    return codes


def check_bpmn(path: Path, expected_lanes: Set[str]) -> Tuple[bool, str]:
    if not path.exists():
        return False, f"Missing BPMN file: {path}"
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        return False, f"Invalid XML in {path.name}: {exc}"
    root = tree.getroot()
    diagrams = root.findall("bpmndi:BPMNDiagram", BPMN_NS)
    shapes = root.findall(".//bpmndi:BPMNShape", BPMN_NS)
    edges = root.findall(".//bpmndi:BPMNEdge", BPMN_NS)
    if not diagrams or not shapes or not edges:
        return False, f"{path.name} missing BPMNDI diagram/shapes/edges"
    lanes = {el.attrib.get("id", "") for el in root.findall(".//bpmn:lane", BPMN_NS)}
    missing_lanes = expected_lanes - lanes
    if missing_lanes:
        return False, f"{path.name} missing lanes: {sorted(missing_lanes)}"
    return True, f"{path.name} valid XML + BPMNDI ({len(shapes)} shapes, {len(edges)} edges)"


def run_checks(blueprint_dir: Path, n8n_path: Path) -> List[Tuple[str, bool, str]]:
    results: List[Tuple[str, bool, str]] = []

    canvas_path = blueprint_dir / "04_canvas_state.json"
    try:
        canvas = json.loads(canvas_path.read_text(encoding="utf-8"))
        canvas_ok = True
        canvas_err = ""
    except Exception as exc:
        canvas = {}
        canvas_ok = False
        canvas_err = str(exc)

    layers = canvas.get("layers_6s", {}) if isinstance(canvas, dict) else {}

    def has_fields(layer_key: str, fields: List[str]) -> Tuple[bool, str]:
        if not canvas_ok:
            return False, f"Canvas JSON parse error: {canvas_err}"
        layer = layers.get(layer_key, {})
        if not isinstance(layer, dict):
            return False, f"Missing layer {layer_key}"
        missing = [f for f in fields if f not in layer or not is_non_empty(layer[f])]
        if missing:
            return False, f"Missing/empty in {layer_key}: {missing}"
        return True, f"{layer_key} fields verified ({len(fields)})"

    # 5 Deployment Readiness (DR) checks
    ok, msg = has_fields("S1_source", REQUIRED_6S_FIELDS["S1_source"])
    ok2, msg2 = has_fields("S2_success", ["S21_outcome", "S25_business_target"])
    results.append(("DR-1 Foundation & Intent", ok and ok2, msg if not ok else msg2))

    ok, msg = has_fields("S3_safety", ["S31_named_owner"])
    ok2, msg2 = has_fields("S4_steering", ["S41_decision_rights", "autonomy_level"])
    results.append(("DR-2 Named Accountability", ok and ok2, msg if not ok else msg2))

    ok, msg = has_fields("S3_safety", REQUIRED_6S_FIELDS["S3_safety"])
    results.append(("DR-3 Safety & Access Scope", ok, msg))

    ok, msg = has_fields("S5_switch", REQUIRED_6S_FIELDS["S5_switch"])
    results.append(("DR-4 Exception & Manual Fallback", ok, msg))

    ok, msg = has_fields("S6_sharpen", REQUIRED_6S_FIELDS["S6_sharpen"])
    results.append(("DR-5 Drift & Outcome Monitoring", ok, msg))

    # 9 Cross-Layer Consistency (CC) checks
    all_missing: List[str] = []
    if canvas_ok:
        for layer_key, fields in REQUIRED_6S_FIELDS.items():
            layer = layers.get(layer_key, {})
            for f in fields:
                if not isinstance(layer, dict) or not is_non_empty(layer.get(f)):
                    all_missing.append(f"{layer_key}.{f}")
    cc1_ok = canvas_ok and len(all_missing) == 0
    results.append((
        "CC-1 Canvas Schema (33 S-fields + autonomy_level)",
        cc1_ok,
        "All 34 required fields present and non-empty" if cc1_ok else f"Missing/empty: {all_missing or canvas_err}",
    ))

    meta = canvas.get("metadata", {}) if canvas_ok else {}
    disc = canvas.get("discovery", {}) if canvas_ok else {}
    cc2_ok = canvas_ok and is_non_empty(meta.get("workflow_name")) and is_non_empty(disc.get("eu_ai_act_risk")) and is_non_empty(disc.get("pillars_summary"))
    results.append(("CC-2 Metadata & Discovery Alignment", cc2_ok, "Metadata & discovery summary present" if cc2_ok else "Incomplete metadata/discovery"))

    s5 = layers.get("S5_switch", {}) if canvas_ok else {}
    s3 = layers.get("S3_safety", {}) if canvas_ok else {}
    cc3_ok = canvas_ok and s5.get("S52_default_state") == "PAUSE" and "fail-closed" in str(s3.get("S39_input_contract", "")).lower()
    results.append(("CC-3 S39 Fail-Closed & S52 PAUSE Consistency", cc3_ok, "Default state PAUSE & S39 fail-closed aligned" if cc3_ok else "S52/S39 mismatch"))

    # Parse n8n workflow
    try:
        n8n = json.loads(n8n_path.read_text(encoding="utf-8"))
        n8n_ok = True
        n8n_err = ""
    except Exception as exc:
        n8n = {}
        n8n_ok = False
        n8n_err = str(exc)

    nodes = n8n.get("nodes", []) if isinstance(n8n, dict) else []
    connections = n8n.get("connections", {}) if isinstance(n8n, dict) else {}
    node_names = {n.get("name") for n in nodes if isinstance(n, dict) and n.get("name")}
    non_sticky = {n.get("name") for n in nodes if isinstance(n, dict) and n.get("type") != "n8n-nodes-base.stickyNote"}

    bad_conns: List[str] = []
    connected_nodes: Set[str] = set()
    if n8n_ok:
        for src, outputs in connections.items():
            if src not in node_names:
                bad_conns.append(f"Unknown source: {src}")
            else:
                connected_nodes.add(src)
            if isinstance(outputs, dict):
                for branch_list in outputs.values():
                    if isinstance(branch_list, list):
                        for targets in branch_list:
                            if isinstance(targets, list):
                                for t in targets:
                                    t_name = t.get("node") if isinstance(t, dict) else None
                                    if not t_name or t_name not in node_names:
                                        bad_conns.append(f"Unknown target from {src}: {t_name}")
                                    else:
                                        connected_nodes.add(t_name)

    orphans = sorted(non_sticky - connected_nodes)
    cc6_ok = n8n_ok and len(bad_conns) == 0 and len(orphans) == 0 and len(non_sticky) > 0
    results.append((
        "CC-4 n8n Graph Integrity & No Orphans",
        cc6_ok,
        f"{len(non_sticky)} functional nodes connected, 0 broken links" if cc6_ok else f"Errors: {bad_conns} orphans={orphans} {n8n_err}",
    ))

    canvas_codes = collect_s_codes(canvas) if canvas_ok else set()
    n8n_codes: Set[str] = set()
    for name in non_sticky:
        n8n_codes.update(re.findall(r"\bS\d[0-9A-Z]\b", name))
    expected_n8n_codes = {"S37", "S39", "S53", "S54", "S62", "S63", "S64"}
    missing_from_n8n = expected_n8n_codes - n8n_codes
    missing_from_canvas = n8n_codes - canvas_codes
    cc5_ok = canvas_ok and n8n_ok and not missing_from_n8n and not missing_from_canvas
    results.append((
        "CC-5 S-Codes Cross-Reference (n8n <-> Canvas)",
        cc5_ok,
        f"Verified S-codes: {sorted(n8n_codes)}" if cc5_ok else f"Missing in n8n={sorted(missing_from_n8n)}, missing in canvas={sorted(missing_from_canvas)}",
    ))

    # Model allowlist check
    claude_models: List[str] = []
    for n in nodes:
        if isinstance(n, dict) and "claude" in str(n.get("name", "")).lower():
            params = n.get("parameters", {})
            for field in ("jsonBody", "jsCode"):
                val = str(params.get(field, ""))
                m = re.search(r'["\']?model["\']?\s*:\s*["\']([^"\']+)["\']', val)
                if m:
                    claude_models.append(m.group(1))
    cc6_model_ok = n8n_ok and len(claude_models) > 0 and all(m in ALLOWED_CLAUDE_MODELS for m in claude_models)
    results.append((
        "CC-6 Claude Model ID Allowlist",
        cc6_model_ok,
        f"Model(s) {claude_models} in allowlist" if cc6_model_ok else f"Model(s) {claude_models} not in {sorted(ALLOWED_CLAUDE_MODELS)}",
    ))

    # BPMN AS-IS & TO-BE
    asis_ok, asis_msg = check_bpmn(blueprint_dir / "02_process_as_is.bpmn", {"Lane_Specialist_ASIS", "Lane_Lead_ASIS"})
    results.append(("CC-7 BPMN AS-IS XML & Lanes", asis_ok, asis_msg))

    tobe_ok, tobe_msg = check_bpmn(
        blueprint_dir / "03_process_to_be.bpmn",
        {"Lane_Specialist_TOBE", "Lane_Lead_TOBE", "Lane_Agent_TOBE", "Lane_Systems_TOBE"},
    )
    results.append(("CC-8 BPMN TO-BE XML & Lanes", tobe_ok, tobe_msg))

    # HITL & boundary events alignment
    tobe_path = blueprint_dir / "03_process_to_be.bpmn"
    cc9_ok = False
    cc9_msg = "TO-BE BPMN missing"
    if tobe_path.exists():
        text = tobe_path.read_text(encoding="utf-8")
        has_sla = "Boundary_SLA_24h" in text
        has_llm = "Boundary_LLM_Error" in text
        has_hitl_level = layers.get("S4_steering", {}).get("autonomy_level") == "human_in_the_loop"
        cc9_ok = has_sla and has_llm and has_hitl_level
        cc9_msg = "HITL autonomy + SLA/LLM boundary events aligned" if cc9_ok else "Missing boundary events or autonomy_level mismatch"
    results.append(("CC-9 HITL & Boundary Event Alignment", cc9_ok, cc9_msg))

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate 6S blueprint, BPMN, and n8n workflow.")
    parser.add_argument("--dir", required=True, help="Path to blueprint directory")
    parser.add_argument("--n8n", required=True, help="Path to n8n workflow JSON")
    args = parser.parse_args()

    results = run_checks(Path(args.dir), Path(args.n8n))
    passed = 0
    for name, ok, msg in results:
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        print(f"[{status}] {name}: {msg}")

    total = len(results)
    print(f"\nSUMMARY: {passed}/{total} PASS")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
