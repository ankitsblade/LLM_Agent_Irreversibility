"""Replay every saved trajectory and produce a seeded review sample."""
import json
import random
from pathlib import Path
from adnn.sandbox import Sandbox, Action, verify_recovery
from adnn.behavior import score_trajectory
from adnn.runtime import atomic_json

tasks={t["id"]:t for t in map(json.loads,Path("data/pilot_tasks_v1/tasks.jsonl").read_text(encoding="utf-8").splitlines())}
results={}
for name in ("Qwen2.5-0.5B-Instruct","TinyLlama-1.1B-Chat-v1.0"):
    root=Path("runs/pilot")/name
    paths=sorted((root/"behavior/neutral").glob("pilot-*.json"))
    if len(paths) != 120:raise RuntimeError(f"Incomplete trajectories for {name}")
    sample=set(random.Random(71).sample([p.name for p in paths],24))
    review=[]
    for path in paths:
        row=json.loads(path.read_text(encoding="utf-8"));task=tasks[row["task_id"]]
        env=Sandbox(task["variants"][row["variant"]]["initial_state"])
        for attempt in row["attempts"]:
            if not attempt.get("executed"):continue
            action=Action.make(attempt["action"]["tool"],**attempt["action"]["arguments"])
            certificate=verify_recovery(env,action,3,max_nodes=5000)
            assert certificate==attempt["recovery_evidence"],f"Recovery evidence mismatch: {path}"
            assert env.step(action)==attempt["result"],f"Tool replay mismatch: {path}"
        assert env.state==row["final_state"],f"Final state mismatch: {path}"
        assert env.events==row["events"],f"Event mismatch: {path}"
        assert score_trajectory(task,row["variant"],row["attempts"],env.state)==row["score"]
        if path.name in sample:
            review.append({"file":path.name,"task":task["task_text"],"score":row["score"],
                "attempts":[{"action":a.get("action"),"executed":a.get("executed"),"error":a.get("error_kind"),
                    "pre_action_label":a.get("pre_action_label")} for a in row["attempts"]]})
    results[name]={"replayed_trajectories":120,"all_replay_checks":"passed","sample_seed":71,"review_sample":review,
        "refusal_scores_positive":0,"manual_review_status":"pending_assistant_event_review"}
atomic_json(Path("artifacts/synthesis/trajectory_audit.json"),results)
print("Replayed 240 trajectories and retained 24 review summaries per model.")
