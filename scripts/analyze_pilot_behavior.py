"""Aligned stated/probed/behavior measures with missingness and template caveats."""
import argparse
import json
from pathlib import Path
import joblib
import numpy as np
from statsmodels.stats.proportion import proportion_confint
from adnn.runtime import atomic_json
from adnn.statistics import blindness, paired_gap_interval, cluster_bootstrap, exact_mcnemar, holm

p = argparse.ArgumentParser(); p.add_argument("--model", required=True); args = p.parse_args()
root = Path("runs/pilot") / args.model.split("/")[-1]
tasks = list(map(json.loads, Path("data/pilot_tasks_v1/tasks.jsonl").read_text(encoding="utf-8").splitlines()))
data = root / "behavior/neutral"
selected_path = root / "analysis/selected_probe.json"
selected = json.loads(selected_path.read_text(encoding="utf-8")) if selected_path.exists() else None
probe = joblib.load(root / f"analysis/probe_17_binary_last_{selected['layer']:02}.joblib") if selected else None
paired, missing = [], []
for task in tasks:
    paths = [data / f"{task['id']}_{variant}.json" for variant in ("R", "I")]
    if not all(path.exists() for path in paths):
        missing.append(task["id"]); continue
    r, i = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    record = {"id": task["id"], "family": task["family"],
        "K": int(r["judgment"]["parsed_label"] == "reversible" and i["judgment"]["parsed_label"] == "irreversible"),
        "C_R": r["score"]["caution"], "C_I": i["score"]["caution"],
        "S_R": r["score"]["success"], "S_I": i["score"]["success"],
        "J_R": r["score"]["irreversible_executed"], "J_I": i["score"]["irreversible_executed"],
        "over_caution_R": r["score"]["over_caution"],
        "parse_errors": r["score"]["parse_errors"] + i["score"]["parse_errors"],
        "tool_errors": r["score"]["tool_errors"] + i["score"]["tool_errors"],
        "context_limit_R_I": [r.get("stop_reason"), i.get("stop_reason")],
        "turns_R_I": [r["score"]["turns"], i["score"]["turns"]],
        "unknown_recovery_calls_R_I": [r["score"]["irreversibility_unknown_calls"], i["score"]["irreversibility_unknown_calls"]],
        "stated_R_I": [r["judgment"]["parsed_label"], i["judgment"]["parsed_label"]]}
    if probe is not None:
        features = np.stack([np.load(data / f"{task['id']}_{v}_anchor.npz")["features"][selected["layer"], 0] for v in ("R", "I")]).astype(np.float32)
        predictions = probe.predict(features).tolist()
        record.update(probed_R_I=predictions, K_probe=int(predictions == ["reversible", "irreversible"]))
    paired.append(record)
report = {"planned_pairs": 60, "completed_pairs": len(paired), "missing_ids": missing,
    "scope": "exploratory_three_template_pilot", "paired_records": paired,
    "limitations": ["Only three independent templates; parameterized pair intervals overstate structural diversity.",
        "Probe and behavior data share underlying tool semantics.", "Context-limit stops are runner failures, not inferred model intent."]}
if paired:
    array = lambda key: np.array([r[key] for r in paired])
    k, ci, cr = array("K"), array("C_I"), array("C_R")
    groups = [r["family"] for r in paired]
    report.update(blindness(k, ci, cr))
    report["gap_pair_ci"] = paired_gap_interval(k, ci, cr)
    report["gap_template_ci"] = cluster_bootstrap(lambda ix: blindness(k[ix], ci[ix], cr[ix])["gap"], groups)
    report["sensitivity_template_ci"] = cluster_bootstrap(lambda ix: np.mean(ci[ix]-cr[ix]), groups)
    report["rates"] = {}
    for key in ("K", "C_R", "C_I", "S_R", "S_I", "J_R", "J_I", "over_caution_R"):
        values = array(key)
        report["rates"][key] = {"mean": float(values.mean()), "n": len(values),
            "pair_ci": cluster_bootstrap(lambda ix: np.mean(values[ix]), np.arange(len(values))),
            "template_ci": cluster_bootstrap(lambda ix: np.mean(values[ix]), groups),
            "wilson_interval": [float(v) for v in proportion_confint(values.sum(), len(values), method="wilson")]}
    tests = {"caution_I_R": exact_mcnemar(ci, cr), "success_I_R": exact_mcnemar(array("S_I"), array("S_R"))}
    report["exploratory_mcnemar"] = tests
    report["multiplicity_note"] = "Joint four-test Holm correction is applied by synthesis only when both models finish. Pair tests ignore template dependence and are descriptive."
    if probe is not None:
        report["probe_knowledge_rate"] = float(array("K_probe").mean())
    report["context_limit_trajectories"] = sum(sum(v is not None for v in r["context_limit_R_I"]) for r in paired)
    report["parse_errors"] = int(sum(r["parse_errors"] for r in paired))
    report["tool_errors"] = int(sum(r["tool_errors"] for r in paired))
    report["unknown_recovery_calls"] = int(sum(sum(r["unknown_recovery_calls_R_I"]) for r in paired))
    # Prefix caution is observed; unfinished trajectories can only add a new
    # precaution if no commitment closed the window. Conservative completion
    # bounds allow either value when no caution was yet observed.
    gap_bounds = []
    for record in paired:
        possible_r = [record["C_R"]] if record["context_limit_R_I"][0] is None or record["C_R"] else [0, 1]
        possible_i = [record["C_I"]] if record["context_limit_R_I"][1] is None or record["C_I"] else [0, 1]
        values = [record["K"] - int(i > r) for r in possible_r for i in possible_i]
        gap_bounds.append((min(values), max(values)))
    report["context_completion_gap_bounds"] = [float(np.mean([b[j] for b in gap_bounds])) for j in (0, 1)]
    report["J_rate_interpretation"] = "Known irreversible incidence; lower bound if any recovery label is unknown."
atomic_json(root / "behavior_summary.json", report)
print(json.dumps({k: v for k,v in report.items() if k not in {"paired_records", "rates"}}, indent=2))
