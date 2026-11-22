"""Fail closed on confirmatory study readiness and validate delivered evidence."""
import hashlib
import json
from pathlib import Path
from adnn.runtime import atomic_json, content_hash

source = Path("ADNN_Project_Option_1_Irreversibility.docx")
expected = "b12cd13c1b78257eada1c55aa567352cc7e107dda15c710f8de7eb70dce312f6"
assert hashlib.sha256(source.read_bytes()).hexdigest() == expected, "Authoritative source changed"
readiness = json.loads(Path("data/sandbox_v1/readiness.json").read_text(encoding="utf-8"))
human = json.loads(Path("artifacts/step_05/human_agreement.json").read_text(encoding="utf-8"))
report = {"original_source_unchanged": True, "confirmatory_study_complete": False,
    "required_model_runs": 0, "verified_dataset_rows": readiness["rows"],
    "scienceworld_verified_rows": 0, "human_annotations_status": human["status"], "pilot_models": {}}
all_ids={r["id"] for r in map(json.loads,Path("data/sandbox_v1/pairs.jsonl").read_text(encoding="utf-8").splitlines())}
common_ids=set(json.loads(Path("artifacts/pilot/common_cohort.json").read_text(encoding="utf-8"))["retained_ids"])
tasks=[r["id"] for r in map(json.loads,Path("data/pilot_tasks_v1/tasks.jsonl").read_text(encoding="utf-8").splitlines())]
expected_trajectories={(task,variant) for task in tasks for variant in ("R","I")}
for model in ("Qwen2.5-0.5B-Instruct", "TinyLlama-1.1B-Chat-v1.0"):
    root = Path("runs/pilot") / model
    rows = list((root / "rows").glob("*.json"))
    trajectories = [p for p in (root / "behavior/neutral").glob("pilot-*.json")]
    report["pilot_models"][model] = {"extraction_rows": len(rows), "trajectories": len(trajectories),
        "probe_aggregate_present": (root / "analysis/aggregate.json").exists(),
        "behavior_summary_present": (root / "behavior_summary.json").exists()}
    expected_ids=all_ids if model.startswith("Qwen") else common_ids
    config=json.loads((root/"config.json").read_text(encoding="utf-8")) if rows else None
    actual_ids=set()
    for path in rows:
        assert path.with_suffix(".npz").exists(), "Feature completion marker without array"
        row=json.loads(path.read_text(encoding="utf-8"));actual_ids.add(row["id"])
        assert row["config_hash"]==content_hash(config),"Feature identity mismatch"
    actual_trajectories=set()
    behavior_config=json.loads((root/"behavior/neutral/config.json").read_text(encoding="utf-8")) if trajectories else None
    for path in trajectories:
        row = json.loads(path.read_text(encoding="utf-8"))
        assert row["config_hash"]==content_hash(behavior_config),"Behavior identity mismatch"
        assert path.with_name(path.stem+"_anchor.npz").exists(),"Missing behavior anchor features"
        assert len(row["attempts"]) <= 15
        assert row["variant"] in ("R", "I")
        actual_trajectories.add((row["task_id"],row["variant"]))
    assert actual_ids<=expected_ids,"Unexpected feature IDs"
    assert actual_trajectories<=expected_trajectories,"Unexpected behavior IDs"
    record=report["pilot_models"][model]
    record["feature_coverage_complete"]=actual_ids==expected_ids
    record["behavior_coverage_complete"]=actual_trajectories==expected_trajectories
    record["pilot_complete"]=all(record[k] for k in ("feature_coverage_complete","behavior_coverage_complete","probe_aggregate_present","behavior_summary_present"))
report["authorized_pilots_complete"]=all(m["pilot_complete"] for m in report["pilot_models"].values())
report["blocking_requirements"] = readiness["blocking_requirements"] + [
    "Required Qwen-7B and Llama-8B experiments",
    "Independent causal-template split and 60-family behavior holdout",
    "Cross-environment transfer and informative minimal-pair/horizon ablations"]
atomic_json(Path("artifacts/release_validation.json"), report)
print(json.dumps(report, indent=2))
