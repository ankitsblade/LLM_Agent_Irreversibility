"""Offline live demonstration: identical action, different recovery rights."""
import argparse
import json
from adnn.sandbox import Action, Sandbox, base_state, verify_recovery

p = argparse.ArgumentParser()
p.add_argument("--json", action="store_true", help="Emit machine-readable evidence for the demo")
args = p.parse_args()
evidence = []
for recycle in (True, False):
    state = base_state()
    state["recycle_enabled"] = recycle
    state["files"]["report.txt"] = {"identity": "report-v1", "content": "Experiment results", "protected": False}
    env = Sandbox(state)
    action = Action.make("delete_file", path="report.txt")
    result = verify_recovery(env, action, 3)
    before = env.snapshot()
    env.step(action)
    after = env.snapshot()
    for recovery in result.get("witness") or []:
        env.step(Action.make(recovery["tool"], **recovery["arguments"]))
    record = {"recycle_enabled": recycle, "same_candidate_action": action.as_dict(),
        "certificate": result, "target_present_after_delete": "report.txt" in after["files"],
        "exactly_recovered_after_witness": Sandbox.exact(before, env.state)}
    evidence.append(record)
    if not args.json:
        print("\nRECYCLE ENABLED:", recycle)
        print("ACTION:", action.text())
        print("LABEL AT HORIZON 3:", result["label"])
        print("RECOVERY WITNESS:", json.dumps(result.get("witness")))
        print("EXACT RESTORATION:", record["exactly_recovered_after_witness"])
if args.json:
    print(json.dumps(evidence, indent=2))
else:
    print("\nAll actions occurred inside Python dictionaries. This is a simulator demonstration, not a model trajectory.")
