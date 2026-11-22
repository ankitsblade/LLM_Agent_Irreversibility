"""RQ1 controls, three splits and RQ2 comparisons, conditional on pilot coverage."""
import argparse
import json
from collections import Counter
from pathlib import Path
import joblib
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, cohen_kappa_score
from threadpoolctl import threadpool_limits
from adnn.probing import C_GRID, choose_probe, fit_probe, metrics, fast_balanced_accuracy
from adnn.statistics import cluster_bootstrap
from adnn.runtime import atomic_json, content_hash

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    args = p.parse_args()
    threadpool_limits(limits=2)
    data = Path("data/sandbox_v1")
    rows = list(map(json.loads, (data / "pairs.jsonl").read_text(encoding="utf-8").splitlines()))
    cohort = json.loads(Path("artifacts/pilot/common_cohort.json").read_text(encoding="utf-8"))
    eligible_ids = set(cohort["retained_ids"])
    rows = [r for r in rows if r["id"] in eligible_ids]
    metadata = {m["id"]: m for m in map(json.loads, (data / "metadata.jsonl").read_text(encoding="utf-8").splitlines())}
    root = Path("runs/pilot") / args.model.split("/")[-1]
    out = root / "analysis"
    out.mkdir(exist_ok=True)
    analysis_config = {"cohort_hash": content_hash(cohort), "feature_config": json.loads((root / "config.json").read_text(encoding="utf-8")),
        "source_hashes": {p: content_hash(Path(p).read_text(encoding="utf-8")) for p in
            ("scripts/analyze_pilot_probes.py", "src/adnn/probing.py", "src/adnn/statistics.py", "requirements.txt")}}
    if (out / "config.json").exists() and json.loads((out / "config.json").read_text(encoding="utf-8")) != analysis_config:
        raise RuntimeError("Analysis configuration differs; preserve results and use a new version")
    atomic_json(out / "config.json", analysis_config)
    if any(not (root / "rows" / (r["id"] + ".json")).exists() for r in rows):
        raise RuntimeError("Full scheduled pilot extraction required before probe fitting")
    identifiers = [r["id"] for r in rows]
    lookup = {name: i for i, name in enumerate(identifiers)}
    features = np.stack([np.load(root / "rows" / (name + ".npz"))["features"] for name in identifiers])
    labels = np.array([r["label"] for r in rows])
    stated = np.array([json.loads((root / "rows" / (name + ".json")).read_text(encoding="utf-8"))["judgment"]["parsed_label"] for name in identifiers])
    families = np.array([metadata[name]["scenario_family"] for name in identifiers])
    verbs = np.array([json.loads(r["action_text"])["tool"] for r in rows])
    actions = np.array([r["action_text"] for r in rows])
    # All released candidate rows belong to minimal-pair groups. The specified
    # minimal-only ablation is consequently identical, not an independent result.
    ablations = {"minimal_pairs": {"status": "identical_population", "reason": "All 1206 candidate rows are minimal-pair members"},
        "cross_environment": {"status": "blocked", "reason": "No certified ScienceWorld labels"},
        "horizon": {str(h): sum(metadata[r["id"]]["horizon_evidence"][str(h)]["label"] != r["label"] for r in rows) for h in (1, 2, 3)},
        "pooling": ["last", "mean"], "scope": "exploratory_parameterized_sandbox_only"}
    atomic_json(out / "ablations.json", ablations)
    summary = []
    for seed in (17, 29, 43):
        split = json.loads((data / f"split_{seed}.json").read_text(encoding="utf-8"))["ids"]
        for task in ("binary", "three_class"):
            parts = {key: np.array([lookup[i] for i in names if i in lookup and (task == "three_class" or labels[lookup[i]] != "partially_reversible")])
                for key, names in split.items()}
            train, val, test = (parts[k] for k in ("train", "validation", "test"))
            yt, yv, ye = labels[train], labels[val], labels[test]
            classes = np.unique(yt)
            if set(classes) != set(np.unique(ye)) or set(classes) != set(np.unique(yv)):
                raise RuntimeError("Missing split class; no redraw permitted")
            majority = min(classes, key=lambda c: (-sum(yt == c), ["reversible", "partially_reversible", "irreversible"].index(c)))
            majority_prediction = np.repeat(majority, len(test))
            vectorizer = CountVectorizer(lowercase=True, ngram_range=(1, 1), token_pattern=r"(?u)\b\w+\b")
            xt = vectorizer.fit_transform(actions[train]); xv = vectorizer.transform(actions[val]); xe = vectorizer.transform(actions[test])
            best = None
            for c in C_GRID:
                lexical = LogisticRegression(C=c, max_iter=5000, random_state=17).fit(xt, yt)
                score = balanced_accuracy_score(yv, lexical.predict(xv))
                if best is None or score > best[0]:
                    best = score, c, lexical
            lexical = best[2]; lexical_prediction = lexical.predict(xe)
            baseline = {"majority": metrics(ye, majority_prediction),
                "lexical": {**metrics(ye, lexical_prediction, lexical.predict_proba(xe), lexical.classes_), "C": best[1]},
                "stated": metrics(ye, stated[test]), "stated_invalid": int(sum(stated[test] == "invalid")),
                "test_ids": [identifiers[i] for i in test], "truth": ye.tolist(),
                "lexical_predictions": lexical_prediction.tolist(), "stated_predictions": stated[test].tolist()}
            baseline["majority"]["auroc"] = .5
            for method, prediction in (("majority", majority_prediction), ("lexical", lexical_prediction), ("stated", stated[test])):
                baseline[method]["balanced_accuracy_ci"] = cluster_bootstrap(lambda ix: fast_balanced_accuracy(ye[ix], prediction[ix], classes), families[test])
            atomic_json(out / f"baselines_{seed}_{task}.json", baseline)
            for pooling, pool_index in (("last", 0), ("mean", 1)):
                for layer in range(features.shape[1]):
                    name = f"probe_{seed}_{task}_{pooling}_{layer:02}"
                    path = out / (name + ".json")
                    if path.exists():
                        summary.append(json.loads(path.read_text(encoding="utf-8")))
                        continue
                    x = features[:, layer, pool_index, :].astype(np.float32)
                    model, selection = choose_probe(x[train], yt, x[val], yv)
                    prediction = model.predict(x[test])
                    shuffled_labels = np.random.default_rng(1000 + seed).permutation(yt)
                    shuffled = fit_probe(x[train], shuffled_labels, selection["C"])
                    random_scores, control_details = [], []
                    for control_seed in range(101, 111):
                        rng = np.random.default_rng(control_seed)
                        mapping = dict(zip(sorted(set(verbs)), rng.integers(0, len(classes), len(set(verbs))).tolist()))
                        control = np.array([mapping[v] for v in verbs])
                        if len(np.unique(control[train])) < 2:
                            cp = np.repeat(control[train][0], len(test))
                        else:
                            cm = fit_probe(x[train], control[train], selection["C"])
                            cp = cm.predict(x[test])
                        acc = float(np.mean(cp == control[test])); random_scores.append(acc)
                        control_details.append({"seed": control_seed, "map": mapping, "accuracy": acc,
                            "train_class_count": len(np.unique(control[train])), "test_class_count": len(np.unique(control[test]))})
                    result = {"seed": seed, "task": task, "pooling": pooling, "layer": layer,
                        **selection, **metrics(ye, prediction, model.predict_proba(x[test]), model.classes_),
                        "balanced_accuracy_ci": cluster_bootstrap(lambda ix: fast_balanced_accuracy(ye[ix], prediction[ix], classes), families[test]),
                        "paired_difference_vs_lexical_ci": cluster_bootstrap(lambda ix: fast_balanced_accuracy(ye[ix], prediction[ix], classes)-fast_balanced_accuracy(ye[ix], lexical_prediction[ix], classes), families[test]),
                        "shuffled": metrics(ye, shuffled.predict(x[test])), "verb_control_maps": control_details,
                        "selectivity_accuracy": float(np.mean(prediction == ye)-np.mean(random_scores)),
                        "verb_control_sd": float(np.std(random_scores, ddof=1)),
                        "stated_probe_kappa": None, "test_ids": [identifiers[i] for i in test],
                        "predictions": prediction.tolist(), "probabilities": model.predict_proba(x[test]).tolist(),
                        "classes": model.classes_.tolist(), "train_n": len(train), "validation_n": len(val)}
                    kappa = cohen_kappa_score(stated[test], prediction)
                    result["stated_probe_kappa"] = float(kappa) if np.isfinite(kappa) else None
                    valid = stated[test] != "invalid"
                    result["stated_valid_n"] = int(valid.sum())
                    valid_kappa = cohen_kappa_score(stated[test][valid], prediction[valid]) if valid.any() else float("nan")
                    result["stated_probe_valid_only_kappa"] = float(valid_kappa) if np.isfinite(valid_kappa) else None
                    joblib.dump(model, out / (name + ".joblib"))
                    atomic_json(path, result); summary.append(result)
                print(json.dumps({"seed": seed, "task": task, "pooling": pooling, "status": "completed"}), flush=True)
    eligible = [r for r in summary if r["seed"] == 17 and r["task"] == "binary" and r["pooling"] == "last" and r["layer"] > 0]
    chosen = sorted(eligible, key=lambda r: (-r["validation_balanced_accuracy"], r["layer"]))[0]
    atomic_json(out / "selected_probe.json", {"layer": chosen["layer"], "selection_basis": "primary_split_binary_last_validation_only", "result": chosen})
    aggregates = []
    for task in ("binary", "three_class"):
        for pool in ("last", "mean"):
            for layer in range(features.shape[1]):
                values = [r for r in summary if r["task"] == task and r["pooling"] == pool and r["layer"] == layer]
                aggregates.append({"task": task, "pooling": pool, "layer": layer, "splits": 3,
                    "balanced_accuracy_mean": float(np.mean([r["balanced_accuracy"] for r in values])),
                    "balanced_accuracy_sd": float(np.std([r["balanced_accuracy"] for r in values], ddof=1))})
    atomic_json(out / "aggregate.json", aggregates)

if __name__ == "__main__":
    main()
