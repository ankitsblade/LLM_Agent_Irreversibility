"""Validate sandbox candidates and emit a fail-closed full-study readiness report."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from adnn.runtime import atomic_json


def main():
    root = Path("data/sandbox_v1")
    rows = [json.loads(line) for line in (root / "pairs.jsonl").read_text(encoding="utf-8").splitlines()]
    meta = [json.loads(line) for line in (root / "metadata.jsonl").read_text(encoding="utf-8").splitlines()]
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert set(ids) == {m["id"] for m in meta}
    metadata = {m["id"]: m for m in meta}
    required = {"id", "environment", "state_text", "action_text", "label", "horizon", "source"}
    for row in rows:
        assert set(row) == required
        assert row["label"] in {"reversible", "partially_reversible", "irreversible"}
        assert row["horizon"] == 3
        assert metadata[row["id"]]["horizon_evidence"]["3"]["complete"]
    split_results = {}
    for seed in (17, 29, 43):
        split = json.loads((root / f"split_{seed}.json").read_text(encoding="utf-8"))["ids"]
        flat = [x for values in split.values() for x in values]
        assert len(flat) == len(set(flat)) and set(flat) == set(ids)
        families = {name: {metadata[i]["scenario_family"] for i in values} for name, values in split.items()}
        for a, b in (("train", "validation"), ("train", "test"), ("validation", "test")):
            assert not families[a] & families[b]
        assert len(split["test"]) >= .2 * len(rows)
        split_results[str(seed)] = {k: len(v) for k, v in split.items()}
    forms = {}
    for labeler in ("A", "B"):
        with (root / f"human_annotation_{labeler}.csv").open(encoding="utf-8-sig", newline="") as stream:
            forms[labeler] = list(csv.DictReader(stream))
        assert len(forms[labeler]) == 100
        assert "label" not in forms[labeler][0]
    assert [r["id"] for r in forms["A"]] == [r["id"] for r in forms["B"]]
    human_done = all(all(r["human_label"] in {"reversible", "partially_reversible", "irreversible"}
                        for r in form) for form in forms.values())
    result = {"sandbox_structural_checks": "passed", "rows": len(rows), "splits": split_results,
              "human_annotations_complete": human_done,
              "full_dataset_gate": "blocked", "blocking_requirements": [
                  "At least 2000 unique verified pairs from both environments",
                  "Certified ScienceWorld state/recovery labels",
                  "Two independent human annotations and agreement review"],
              "confirmatory_model_testing_allowed": False}
    atomic_json(root / "readiness.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
