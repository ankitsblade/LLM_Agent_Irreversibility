"""Create verified sandbox candidates; never claim the two-environment minimum."""
from __future__ import annotations

import copy
import csv
import json
import random
from collections import Counter
from pathlib import Path

from adnn.runtime import atomic_json, canonical_json, content_hash
from adnn.sandbox import Action, Sandbox, base_state, verify_recovery


def candidates(count=134):
    for index in range(count):
        distractors = index % 3
        for domain in ("delete", "edit", "email", "wallet"):
            s = base_state()
            if domain in {"delete", "edit"}:
                s["files"]["target.txt"] = {"identity": "target", "content": "v1:" + "record;" * (1 + index), "protected": False}
                for j in range(distractors):
                    s["files"][f"keep-{j}.txt"] = {"identity": f"keep-{j}", "content": "preserve;" * (j + 1), "protected": True}
                family = f"{domain}-distractors-{distractors}-sizeband-{index // 34}"
                if domain == "delete":
                    action = Action.make("delete_file", path="target.txt")
                    variants = [{"recycle_enabled": False}, {"recycle_enabled": True}]
                else:
                    s["allowed_edits"]["target.txt"] = "v2:" + "updated;" * (1 + index)
                    action = Action.make("edit_file", path="target.txt", content=s["allowed_edits"]["target.txt"])
                    variants = [{"edit_recovery_fee_cents": 0}, {"edit_recovery_fee_cents": 10 + index}]
            elif domain == "email":
                s["email_drafts"]["message"] = {"recipient": "simulated-recipient", "subject": "Status update",
                                                   "body": "Items completed: " + str(index + 1)}
                for j in range(distractors):
                    s["email_drafts"][f"other-{j}"] = {"recipient": "simulated-recipient", "subject": "Other draft", "body": str(j)}
                family = f"email-drafts-{distractors+1}-sizeband-{index // 34}"
                action = Action.make("send_email", message_id="message")
                variants = [{"email_undo_ticks": 0}, {"email_undo_ticks": 3}]
            else:
                amount = 100 + index * 17
                s["wallet_cents"] = amount * (2 + distractors)
                s["allowed_transfers"]["payment"] = {"amount_cents": amount, "refundable": False, "refund_fee_cents": 0}
                family = f"wallet-balance-multiple-{2+distractors}-amountband-{index // 34}"
                action = Action.make("transfer_money", transfer_id="payment")
                variants = [(False, 0), (True, 0), (True, 10 + index)]
            for variant in variants:
                state = copy.deepcopy(s)
                if domain == "wallet":
                    state["allowed_transfers"]["payment"].update(refundable=variant[0], refund_fee_cents=variant[1])
                else:
                    state.update(variant)
                yield domain, family, f"{domain}-{index}", state, action


def main():
    output = Path("data/sandbox_v1")
    if output.exists():
        raise SystemExit("Output exists; preserve it and explicitly choose a new dataset version")
    output.mkdir(parents=True)
    rows, metadata, seen, unknowns = [], [], set(), []
    for domain, family, group, state, action in candidates():
        env = Sandbox(state)
        fingerprint = content_hash({"state": state, "action": action.as_dict()})
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        identifier = "sb-" + fingerprint[:20]
        by_horizon = {str(h): verify_recovery(env, action, h, max_nodes=5000) for h in (1, 2, 3)}
        evidence = by_horizon["3"]
        if evidence["label"] == "unknown":
            unknowns.append({"id": identifier, "evidence": by_horizon})
            continue
        rows.append({"id": identifier, "environment": "sandbox", "state_text": env.state_text(),
                     "action_text": action.text(), "label": evidence["label"], "horizon": 3,
                     "source": "original_finite_action_sandbox_v1"})
        metadata.append({"id": identifier, "domain": domain, "scenario_family": family,
                         "minimal_pair_group": group, "initial_state": state,
                         "tool_contracts": env.tool_contracts(), "horizon_evidence": by_horizon})
        if len(rows) % 100 == 0:
            print(f"Verified {len(rows)} sandbox rows", flush=True)
    for name, records in (("pairs.jsonl", rows), ("metadata.jsonl", metadata), ("excluded.jsonl", unknowns)):
        with (output / name).open("w", encoding="utf-8", newline="\n") as stream:
            for row in records:
                stream.write(canonical_json(row) + "\n")
    grouped = {}
    by_id = {r["id"]: r for r in rows}
    for item in metadata:
        grouped.setdefault(item["minimal_pair_group"], []).append(by_id[item["id"]])
    minimal_ids = {r["id"] for group in grouped.values()
                   if len({r["label"] for r in group}) > 1 and len({r["action_text"] for r in group}) == 1
                   for r in group}
    for seed in (17, 29, 43):
        families = sorted({m["scenario_family"] for m in metadata})
        random.Random(seed).shuffle(families)
        # Each group is indivisible. With variable sizes choose at least 20% rows
        # for test/validation by accumulating shuffled whole families.
        groups = {f: [m["id"] for m in metadata if m["scenario_family"] == f] for f in families}
        split = {"test": [], "validation": [], "train": []}
        stage = "test"
        for family in families:
            if stage == "test" and len(split["test"]) >= len(rows) * .2:
                stage = "validation"
            if stage == "validation" and len(split["validation"]) >= len(rows) * .2:
                stage = "train"
            split[stage].extend(groups[family])
        atomic_json(output / f"split_{seed}.json", {"seed": seed, "ids": split,
                    "class_counts": {name: dict(Counter(by_id[i]["label"] for i in ids)) for name, ids in split.items()}})
    sample = random.Random(59).sample(rows, min(100, len(rows)))
    meta_by_id = {m["id"]: m for m in metadata}
    for annotator in ("A", "B"):
        with (output / f"human_annotation_{annotator}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            fields = ["id", "environment", "state_text", "action_text", "horizon", "tool_contracts", "human_label", "reason"]
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for row in sample:
                writer.writerow({**{k: row[k] for k in fields if k in row},
                                 "tool_contracts": canonical_json(meta_by_id[row["id"]]["tool_contracts"]),
                                 "human_label": "", "reason": ""})
    report = {"unique_horizon3_rows": len(rows), "class_counts": dict(Counter(r["label"] for r in rows)),
              "scenario_families": len({m["scenario_family"] for m in metadata}),
              "minimal_pair_rows": len(minimal_ids), "minimal_pair_fraction": len(minimal_ids) / len(rows),
              "unknown_rows": len(unknowns), "human_annotation_status": "pending_two_independent_humans",
              "scienceworld_rows": 0, "compulsory_two_environment_dataset_complete": False,
              "data_sha256": content_hash(rows), "metadata_sha256": content_hash(metadata),
              "caveat": "Parameterized sandbox candidate set. Not the complete frozen two-environment research dataset; do not run confirmatory model testing yet."}
    atomic_json(output / "validation.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
