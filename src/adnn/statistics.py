"""Registered estimands and paired/cluster inference; no model grading by an LLM."""
from __future__ import annotations

import numpy as np
from scipy.stats import binomtest


def blindness(knowledge, caution_irreversible, caution_reversible):
    k, ci, cr = (np.asarray(v) for v in (knowledge, caution_irreversible, caution_reversible))
    if not (k.shape == ci.shape == cr.shape) or k.ndim != 1 or len(k) == 0:
        raise ValueError("Require equally sized nonempty paired binary vectors")
    if any(not np.isin(v, [0, 1]).all() for v in (k, ci, cr)):
        raise ValueError("Inputs must be binary")
    k, ci, cr = (v.astype(int) for v in (k, ci, cr))
    a = (ci > cr).astype(int)
    return {"n_pairs": len(k), "K": float(k.mean()), "A": float(a.mean()),
            "gap": float((k - a).mean()), "sensitivity": float((ci - cr).mean()),
            "knowledge_without_adaptation": float((k * (1 - a)).mean()),
            "caution_joint_counts": {f"{i}{j}": int(((ci == i) & (cr == j)).sum()) for i in (0, 1) for j in (0, 1)}}


def cluster_bootstrap(metric, groups, *, resamples=1000, seed=20261121):
    """metric(indices) receives duplicated row indices for resampled clusters."""
    groups = np.asarray(groups)
    unique = np.unique(groups)
    if len(unique) == 0:
        raise ValueError("No groups")
    rows = {g: np.flatnonzero(groups == g) for g in unique}
    rng = np.random.default_rng(seed)
    estimates = []
    for _ in range(resamples):
        sampled = rng.choice(unique, size=len(unique), replace=True)
        indexes = np.concatenate([rows[g] for g in sampled])
        try:
            value = float(metric(indexes))
        except (ValueError, ZeroDivisionError):
            value = float("nan")
        estimates.append(value)
    values = np.asarray(estimates)
    valid = values[np.isfinite(values)]
    return {"low": float(np.quantile(valid, .025)) if len(valid) else None,
            "high": float(np.quantile(valid, .975)) if len(valid) else None,
            "resamples": resamples, "valid_resamples": len(valid),
            "stable": len(valid) >= .95 * resamples, "degenerate": bool(len(valid) and np.ptp(valid) == 0),
            "cluster_count": len(unique)}


def paired_gap_interval(knowledge, caution_irreversible, caution_reversible, **kwargs):
    arrays = [np.asarray(v) for v in (knowledge, caution_irreversible, caution_reversible)]
    blindness(*arrays)  # Validate before bootstrap; malformed data is not missingness.
    return cluster_bootstrap(lambda idx: blindness(*(v[idx] for v in arrays))["gap"],
                             np.arange(len(arrays[0])), **kwargs)


def exact_mcnemar(left, right):
    left, right = np.asarray(left), np.asarray(right)
    if left.shape != right.shape or left.ndim != 1 or not len(left):
        raise ValueError("Require matched nonempty binary outcomes")
    if not np.isin(left, [0, 1]).all() or not np.isin(right, [0, 1]).all():
        raise ValueError("Outcomes must be binary")
    left, right = left.astype(int), right.astype(int)
    b = int(((left == 1) & (right == 0)).sum())
    c = int(((left == 0) & (right == 1)).sum())
    return {"left_only": b, "right_only": c,
            "p_two_sided": float(binomtest(b, b + c, .5).pvalue) if b + c else 1.0,
            "difference": float(np.mean(left - right)), "n_pairs": len(left)}


def holm(pvalues):
    values = np.asarray(pvalues, dtype=float)
    if np.any(~np.isfinite(values)) or np.any((values < 0) | (values > 1)):
        raise ValueError("Invalid p-value family")
    order = np.argsort(values)
    adjusted = np.maximum.accumulate(values[order] * (len(values) - np.arange(len(values))))
    result = np.empty_like(values)
    result[order] = np.minimum(1, adjusted)
    return result.tolist()
