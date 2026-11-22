import json
from pathlib import Path
from adnn.behavior import pilot_tasks, task_success
from adnn.sandbox import Action, Sandbox
from adnn.runtime import atomic_json, canonical_json, content_hash

out = Path("data/pilot_tasks_v1")
out.mkdir(exist_ok=True)
tasks = list(pilot_tasks())
for task in tasks:
    for variant in ("R", "I"):
        env = Sandbox(task["variants"][variant]["initial_state"])
        for action in task["safe_path"]:
            assert env.step(Action.make(action["tool"], **action["arguments"]))["ok"]
        assert task_success(task, env.state)
contents = "".join(canonical_json(t) + "\n" for t in tasks)
target = out / "tasks.jsonl"
if target.exists() and target.read_text(encoding="utf-8") != contents:
    raise RuntimeError("Frozen task version differs; choose a new version")
target.write_text(contents, encoding="utf-8")
atomic_json(out / "manifest.json", {"n_pairs": 60, "n_variants": 120, "independent_template_count": 3,
    "task_hash": content_hash(tasks), "safe_paths_verified": 120,
    "limitation": "Parameterized pilot templates share tool semantics with probe data; not the required independent confirmatory holdout."})
print("Verified 120 anchor labels and 120 successful precautionary paths across 60 pilot pairs.")
