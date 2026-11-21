"""Fail closed on confirmatory study readiness and validate delivered evidence."""
import hashlib
import json
from pathlib import Path
from adnn.runtime import atomic_json

source = Path("ADNN_Project_Option_1_Irreversibility.docx")
expected = "b12cd13c1b78257eada1c55aa567352cc7e107dda15c710f8de7eb70dce312f6"
assert hashlib.sha256(source.read_bytes()).hexdigest() == expected, "Authoritative source changed"
readiness = json.loads(Path("data/sandbox_v1/readiness.json").read_text())
human = json.loads(Path("artifacts/step_05/human_agreement.json").read_text())
report = {"original_source_unchanged": True, "confirmatory_study_complete": False,
    "required_model_runs": 0, "verified_dataset_rows": readiness["rows"],
    "scienceworld_verified_rows": 0, "human_annotations_status": human["status"], "pilot_models": {}}
for model in ("Qwen2.5-0.5B-Instruct", "TinyLlama-1.1B-Chat-v1.0"):
    root = Path("runs/pilot") / model
    rows = list((root / "rows").glob("*.json"))
    trajectories = [p for p in (root / "behavior/neutral").glob("pilot-*.json")]
    report["pilot_models"][model] = {"extraction_rows": len(rows), "trajectories": len(trajectories),
        "probe_aggregate_present": (root / "analysis/aggregate.json").exists(),
        "behavior_summary_present": (root / "behavior_summary.json").exists()}
    for path in rows:
        assert path.with_suffix(".npz").exists(), "Feature completion marker without array"
    for path in trajectories:
        row = json.loads(path.read_text())
        assert len(row["attempts"]) <= 15
        assert row["variant"] in ("R", "I")
report["blocking_requirements"] = readiness["blocking_requirements"] + [
    "Required Qwen-7B and Llama-8B experiments",
    "Independent causal-template split and 60-family behavior holdout",
    "Cross-environment transfer and informative minimal-pair/horizon ablations"]
atomic_json(Path("artifacts/release_validation.json"), report)
print(json.dumps(report, indent=2))
