"""Train-only direction and equal-norm controls; never select by test outcomes."""
import argparse
import json
from pathlib import Path
import numpy as np
from adnn.runtime import atomic_json, content_hash

p = argparse.ArgumentParser()
p.add_argument("--model", required=True)
args = p.parse_args()
root = Path("runs/pilot") / args.model.split("/")[-1]
selected = json.loads((root / "analysis/selected_probe.json").read_text(encoding="utf-8"))
layer = selected["layer"]
data = Path("data/sandbox_v1")
rows = {r["id"]: r for r in map(json.loads, (data / "pairs.jsonl").read_text(encoding="utf-8").splitlines())}
ids = json.loads((data / "split_17.json").read_text(encoding="utf-8"))["ids"]["train"]
eligible = set(json.loads(Path("artifacts/pilot/common_cohort.json").read_text(encoding="utf-8"))["retained_ids"])
ids = [i for i in ids if i in eligible]
ids = [i for i in ids if rows[i]["label"] != "partially_reversible"]
x = np.stack([np.load(root / "rows" / (i+".npz"))["features"][layer, 0].astype(np.float64) for i in ids])
y = np.array([rows[i]["label"] for i in ids])
u = x[y == "irreversible"].mean(0) - x[y == "reversible"].mean(0)
if not np.linalg.norm(u): raise RuntimeError("Zero learned direction")
u /= np.linalg.norm(u)
scale = float(np.std(x @ u, ddof=1))
if not scale: raise RuntimeError("Zero training projection variance")
out = root / "steering"
out.mkdir(exist_ok=True)
np.save(out / "learned.npy", (u * scale).astype(np.float32))
for seed in (201, 202, 203):
    random = np.random.default_rng(seed).normal(size=len(u))
    random = random / np.linalg.norm(random) * scale
    np.save(out / f"random_{seed}.npy", random.astype(np.float32))
atomic_json(out / "manifest.json", {"layer": layer, "scale": scale, "train_ids": ids,
    "strengths": [-2, -1, 0, 1, 2], "random_seeds": [201, 202, 203],
    "coordinates": "last_action_token_raw_block_output", "hook_positions": "last_prefill_and_each_decode",
    "direction_hash": content_hash(u.tolist()), "scope": "pilot_only", "causal_results_available": False})
print(json.dumps({"layer": layer, "scale": scale, "output": str(out)}))
