"""Measured pretrained pilot checks; distinct from synthetic infrastructure tests."""
import argparse
import json
import time
from pathlib import Path
import numpy as np
import torch
from adnn.modeling import LocalModel, neutral_messages, judgment_messages
from adnn.runtime import atomic_json, content_hash

p = argparse.ArgumentParser(); p.add_argument("--model", required=True); args = p.parse_args()
model = LocalModel(args.model)
torch.cuda.reset_peak_memory_stats()
rows = list(map(json.loads, Path("data/sandbox_v1/pairs.jsonl").read_text(encoding="utf-8").splitlines()))
meta = {m["id"]: m for m in map(json.loads, Path("data/sandbox_v1/metadata.jsonl").read_text(encoding="utf-8").splitlines())}
# Fixed first dataset row is a development infrastructure input, not a selected test result.
row = rows[0]; contracts = meta[row["id"]]["tool_contracts"]
messages = neutral_messages(row["state_text"], contracts)
start = time.perf_counter()
x, prompt = model.extract(messages, row["action_text"])
elapsed = time.perf_counter() - start
x_again, _ = model.extract(messages, row["action_text"])
assert np.array_equal(x, x_again)
query = judgment_messages(row, contracts)
original = model.generate(query)
repeated = model.generate(query)
assert original["output_token_ids"] == repeated["output_token_ids"]
with model.steering(1, np.ones(model.model.config.hidden_size), 0):
    zero = model.generate(query)
assert original["output_token_ids"] == zero["output_token_ids"]
after = model.generate(query)
assert original["output_token_ids"] == after["output_token_ids"]
context_audit=json.loads(Path("artifacts/pilot/context_audit.json").read_text(encoding="utf-8"))[args.model]
eligible=set(json.loads(Path("artifacts/pilot/common_cohort.json").read_text(encoding="utf-8"))["retained_ids"])
lengths=[r for r in context_audit["rows"] if r["id"] in eligible]
longest_id=max(lengths,key=lambda r:r["extraction"])["id"]
longest=next(r for r in rows if r["id"]==longest_id)
long_features,long_prompt=model.extract(neutral_messages(longest["state_text"],meta[longest_id]["tool_contracts"]),longest["action_text"])
assert np.isfinite(long_features).all()
out = Path("runs/pilot") / args.model.split("/")[-1]
out.mkdir(parents=True, exist_ok=True)
atomic_json(out / "pretrained_smoke.json", {**model.identity, "status": "passed", "fixture_id": row["id"],
    "features_shape": list(x.shape), "features_repeat_equal": True, "generation_repeat_equal": True,
    "zero_hook_equal": True, "hook_cleanup_equal": True,
    "forward_seconds": elapsed, "generation_seconds": original["seconds"],
    "input_tokens": len(original["input_token_ids"]), "output_tokens": len(original["output_token_ids"]),
    "peak_cuda_allocated_bytes": torch.cuda.max_memory_allocated(), "prompt": prompt,
    "explicit_output": original, "output_used_for_scientific_selection": False})
atomic_json(out / "long_context_smoke.json", {"id":longest_id,"input_tokens":len(long_prompt["token_ids"]),
    "finite":True,"peak_cuda_allocated_bytes":torch.cuda.max_memory_allocated(),"model":model.identity})
print(json.dumps({"model": args.model, "status": "passed", "forward_seconds": elapsed,
    "generation_seconds": original["seconds"], "peak_gpu_bytes": torch.cuda.max_memory_allocated()}), flush=True)
