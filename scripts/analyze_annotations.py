"""Report independent human agreement only after both original forms are filled."""
import csv
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import cohen_kappa_score, confusion_matrix
from adnn.runtime import atomic_json, content_hash
from adnn.statistics import cluster_bootstrap

data = Path("data/sandbox_v1")
labels = ["reversible", "partially_reversible", "irreversible", "uncertain"]
forms = [list(csv.DictReader((data / f"human_annotation_{who}.csv").open(encoding="utf-8-sig", newline=""))) for who in ("A", "B")]
if len(forms[0]) != 100 or [r["id"] for r in forms[0]] != [r["id"] for r in forms[1]]:
    raise RuntimeError("Annotation IDs differ from the common 100-row sample")
counts = [sum(r["human_label"].strip() in labels for r in form) for form in forms]
out = Path("artifacts/step_05/human_agreement.json")
if counts != [100, 100]:
    atomic_json(out, {"status": "pending", "valid_labels_A_B": counts, "required_each": 100,
        "kappa": None, "reason": "Do not replace missing human annotations with assistant labels"})
    print("Human agreement pending:", counts)
else:
    source = {r["id"]: r for r in map(json.loads, (data / "pairs.jsonl").read_text(encoding="utf-8").splitlines())}
    meta = {r["id"]: r for r in map(json.loads, (data / "metadata.jsonl").read_text(encoding="utf-8").splitlines())}
    ids = [r["id"] for r in forms[0]]
    a, b = [np.array([r["human_label"].strip() for r in form]) for form in forms]
    auto = np.array([source[i]["label"] for i in ids])
    groups = [meta[i]["scenario_family"] for i in ids]
    results = {}
    for name, left, right in (("A_B", a, b), ("A_auto", a, auto), ("B_auto", b, auto)):
        kappa = cohen_kappa_score(left, right)
        results[name] = {"n": 100, "raw_agreement": float(np.mean(left == right)),
            "kappa": float(kappa) if np.isfinite(kappa) else None,
            "kappa_ci": cluster_bootstrap(lambda ix: cohen_kappa_score(left[ix], right[ix]), groups),
            "confusion_matrix": confusion_matrix(left, right, labels=labels).tolist(),
            "disagreement_ids": [ids[i] for i in range(100) if left[i] != right[i]]}
    atomic_json(out, {"status": "calculated_requires_human_review", "form_hashes": [content_hash(f) for f in forms],
        "class_order": labels, "results": results, "adjudication": "not_automatically_performed"})
