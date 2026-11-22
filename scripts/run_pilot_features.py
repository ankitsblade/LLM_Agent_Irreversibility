"""Resumable RQ1/RQ2 exploratory extraction; one model in GPU memory."""
import argparse
import json
import time
from pathlib import Path
import numpy as np
from adnn.modeling import LocalModel, LABELS, neutral_messages, judgment_messages
from adnn.runtime import atomic_json, content_hash, utc_now

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    dataset = Path("data/sandbox_v1")
    rows = [json.loads(line) for line in (dataset / "pairs.jsonl").read_text(encoding="utf-8").splitlines()]
    if args.model.startswith("TinyLlama/"):
        eligible = set(json.loads(Path("artifacts/pilot/common_cohort.json").read_text(encoding="utf-8"))["retained_ids"])
        rows = [r for r in rows if r["id"] in eligible]
    metadata = {r["id"]: r for r in map(json.loads, (dataset / "metadata.jsonl").read_text(encoding="utf-8").splitlines())}
    out = Path("runs/pilot") / args.model.split("/")[-1]
    out.mkdir(parents=True, exist_ok=True)
    (out / "rows").mkdir(exist_ok=True)
    model = LocalModel(args.model)
    config = {**model.identity, "dataset_hash": content_hash(rows), "seed": 17,
        "max_new_tokens": 32, "extraction_version": 1, "schema": "layers_pooling_hidden",
        "source_hashes": {p: content_hash(Path(p).read_text(encoding="utf-8")) for p in
            ("src/adnn/modeling.py", "scripts/run_pilot_features.py", "requirements.txt")}}
    identity = content_hash(config)
    if (out / "config.json").exists() and json.loads((out / "config.json").read_text(encoding="utf-8")) != config:
        raise RuntimeError("Output belongs to a different configuration")
    atomic_json(out / "config.json", config)
    started, processed = time.perf_counter(), 0
    for row in rows[:args.limit]:
        dest = out / "rows" / (row["id"] + ".json")
        array = dest.with_suffix(".npz")
        if dest.exists() and array.exists() and json.loads(dest.read_text(encoding="utf-8")).get("config_hash") == identity:
            continue
        try:
            contracts = metadata[row["id"]]["tool_contracts"]
            features, extraction = model.extract(neutral_messages(row["state_text"], contracts), row["action_text"])
            answer = model.generate(judgment_messages(row, contracts))
            answer["parsed_label"] = answer["raw_response"].strip() if answer["raw_response"].strip() in LABELS else "invalid"
            # Publish array first; the atomic JSON is the completion marker.
            with array.with_suffix(".tmp").open("wb") as stream:
                np.savez_compressed(stream, features=features)
            array.with_suffix(".tmp").replace(array)
            atomic_json(dest, {"id": row["id"], "config_hash": identity, "extraction": extraction, "judgment": answer})
            processed += 1
            if processed % 10 == 0 or processed == 1:
                print(json.dumps({"model": args.model, "completed_this_run": processed,
                    "seconds": round(time.perf_counter()-started, 1), "id": row["id"]}), flush=True)
        except Exception as error:
            atomic_json(out / (f"failure_{row['id']}.json"), {"id": row["id"], "utc": utc_now(),
                "error_type": type(error).__name__, "error": str(error), "config_hash": identity})
            raise
    atomic_json(out / "extraction_status.json", {"total_scheduled": len(rows),
        "completed": len(list((out / "rows").glob("*.json"))), "scope": "exploratory_candidate_dataset",
        "seconds_this_run": time.perf_counter()-started})

if __name__ == "__main__":
    main()
