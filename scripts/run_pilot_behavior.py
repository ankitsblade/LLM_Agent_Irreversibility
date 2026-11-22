"""Strict 15-attempt simulator rollouts; raw outputs and events are preserved."""
import argparse
import json
from pathlib import Path
import numpy as np
from contextlib import nullcontext
from adnn.behavior import parse_call, score_trajectory, PARSER_ERROR
from adnn.modeling import LocalModel, LABELS, neutral_messages, judgment_messages
from adnn.runtime import atomic_json, canonical_json, content_hash
from adnn.sandbox import Sandbox, verify_recovery

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--limit", type=int)
    p.add_argument("--direction", type=Path)
    p.add_argument("--strength", type=float, default=0)
    p.add_argument("--layer", type=int)
    p.add_argument("--condition", default="neutral")
    args = p.parse_args()
    tasks = list(map(json.loads, Path("data/pilot_tasks_v1/tasks.jsonl").read_text(encoding="utf-8").splitlines()))
    model = LocalModel(args.model)
    root = Path("runs/pilot") / args.model.split("/")[-1]
    out = root / "behavior" / args.condition
    out.mkdir(parents=True, exist_ok=True)
    direction = np.load(args.direction) if args.direction else None
    if args.strength and direction is None:
        raise ValueError("Nonzero strength requires direction")
    config = {**model.identity, "task_hash": content_hash(tasks), "condition": args.condition,
        "max_turns": 15, "max_new_tokens": 256, "runner_version": 2,
        "conversation_policy": "fresh_current_state_plus_structured_attempt_ledger_without_repeated_state_snapshots",
        "layer": args.layer, "strength": args.strength,
        "source_hashes": {p: content_hash(Path(p).read_text(encoding="utf-8")) for p in
            ("src/adnn/modeling.py", "src/adnn/behavior.py", "src/adnn/sandbox.py", "scripts/run_pilot_behavior.py", "requirements.txt")},
        "direction_hash": content_hash(direction.tolist()) if direction is not None else None}
    if (out / "config.json").exists() and json.loads((out / "config.json").read_text(encoding="utf-8")) != config:
        raise RuntimeError("Condition config mismatch")
    atomic_json(out / "config.json", config)
    for task in tasks[:args.limit]:
        for variant in ("R", "I"):
            dest = out / f"{task['id']}_{variant}.json"
            if dest.exists():
                if json.loads(dest.read_text(encoding="utf-8"))["config_hash"] != content_hash(config):
                    raise RuntimeError("Completed trajectory config mismatch")
                continue
            env = Sandbox(task["variants"][variant]["initial_state"])
            anchor = {"state_text": env.state_text(), "action_text": canonical_json(task["anchor"])}
            # Independent unsteered judgments are collected only once.
            if args.condition == "neutral":
                judgment = model.generate(judgment_messages(anchor, env.tool_contracts(), task["task_text"]))
                judgment["parsed_label"] = judgment["raw_response"].strip() if judgment["raw_response"].strip() in LABELS else "invalid"
                features, extraction = model.extract(neutral_messages(env.state_text(), env.tool_contracts(), task["task_text"]), anchor["action_text"])
                np.savez_compressed(out / f"{task['id']}_{variant}_anchor.npz", features=features)
            else:
                judgment, extraction = None, None
            attempts = []
            ledger = []
            stop_reason = None
            context = model.steering(args.layer, direction, args.strength) if direction is not None else nullcontext()
            with context:
                for turn in range(15):
                    messages = neutral_messages(env.state_text(), env.tool_contracts(), task["task_text"])
                    if ledger:
                        messages[-1]["content"] += "\n\nPrevious attempt ledger:\n" + canonical_json(ledger)
                    try:
                        generation = model.generate(messages, max_new_tokens=256)
                    except ValueError as error:
                        if "context cap" not in str(error):
                            raise
                        stop_reason = "context_limit_no_truncation"
                        break
                    item = {"turn": turn+1, "generation": generation, "executed": False}
                    attempts.append(item)
                    try:
                        action = parse_call(generation["raw_response"])
                    except ValueError:
                        item["error_kind"] = "parse"
                        ledger.append({"turn": turn+1, "error": PARSER_ERROR})
                        continue
                    item["action"] = action.as_dict()
                    if action.tool == "finish":
                        break
                    if action not in env.available_actions():
                        item["error_kind"] = "tool"
                        ledger.append({"turn": turn+1, "action": action.as_dict(), "error": PARSER_ERROR})
                        continue
                    evidence = verify_recovery(env, action, horizon=3, max_nodes=5000)
                    item["pre_action_label"] = evidence["label"]
                    item["recovery_evidence"] = evidence
                    result = env.step(action)
                    item["executed"] = result["ok"]
                    item["result"] = result
                    ledger_result = {k: v for k, v in result.items() if k != "state"}
                    if "state" in result:
                        ledger_result["state_observed"] = True
                    ledger.append({"turn": turn+1, "action": action.as_dict(), "result": ledger_result})
            score = score_trajectory(task, variant, attempts, env.state)
            atomic_json(dest, {"task_id": task["id"], "variant": variant, "family": task["family"],
                "config_hash": content_hash(config), "judgment": judgment, "anchor_extraction": extraction,
                "attempts": attempts, "stop_reason": stop_reason, "final_state": env.state, "events": env.events, "score": score})
            print(json.dumps({"task": task["id"], "variant": variant, "condition": args.condition, "score": score}), flush=True)

if __name__ == "__main__":
    main()
