from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)


def threshold_at_capacity(scores: np.ndarray, review_rate: float) -> float:
    return float(np.quantile(scores, 1 - review_rate, method="higher"))


def calibration_error(y: np.ndarray, score: np.ndarray, bins: int = 10) -> float:
    edges = np.linspace(0, 1, bins + 1)
    ids = np.clip(np.digitize(score, edges) - 1, 0, bins - 1)
    total = 0.0
    for i in range(bins):
        mask = ids == i
        if mask.any():
            total += mask.mean() * abs(y[mask].mean() - score[mask].mean())
    return float(total)


def metrics(
    y,
    score,
    loss,
    threshold,
    false_positive_cost=35.0,
    missed_multiplier=1.0,
    review_rate=None,
) -> dict:
    y, score, loss = np.asarray(y), np.asarray(score), np.asarray(loss)
    frozen_pred = score >= threshold
    capacity_threshold = (
        threshold_at_capacity(score, float(review_rate)) if review_rate is not None else threshold
    )
    pred = score >= capacity_threshold
    fp = (pred & (y == 0)).sum()
    missed_loss = loss[(~pred) & (y == 1)].sum() * missed_multiplier
    total_loss = max(loss[y == 1].sum(), 1.0)
    return {
        "pr_auc": float(average_precision_score(y, score)),
        "roc_auc": float(roc_auc_score(y, score)),
        "brier": float(brier_score_loss(y, score)),
        "expected_calibration_error": calibration_error(y, score),
        "validation_selected_threshold": float(threshold),
        "capacity_threshold_unlabeled": float(capacity_threshold),
        "review_rate_realized": float(pred.mean()),
        "frozen_threshold_review_rate": float(frozen_pred.mean()),
        "frozen_threshold_recall": float(recall_score(y, frozen_pred, zero_division=0)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall_at_capacity": float(recall_score(y, pred, zero_division=0)),
        "fraud_value_capture": float(loss[pred & (y == 1)].sum() / total_loss),
        "expected_cost": float(fp * false_positive_cost + missed_loss),
    }


def paired_bootstrap_pr_auc(y, a, b, iterations: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    y, a, b = map(np.asarray, (y, a, b))
    diffs = []
    for _ in range(iterations):
        idx = rng.integers(0, len(y), len(y))
        if len(np.unique(y[idx])) < 2:
            continue
        diffs.append(average_precision_score(y[idx], b[idx]) - average_precision_score(y[idx], a[idx]))
    lo, hi = np.quantile(diffs, [0.025, 0.975]) if diffs else (np.nan, np.nan)
    return {"mean_delta_pr_auc": float(np.mean(diffs)), "ci_95_low": float(lo), "ci_95_high": float(hi), "samples": len(diffs)}


def capacity_curve(y, scores, loss, rates, fp_cost, missed_multiplier):
    rows = []
    for rate in rates:
        t = threshold_at_capacity(scores, rate)
        rows.append(
            {
                "target_review_rate": rate,
                **metrics(y, scores, loss, t, fp_cost, missed_multiplier, review_rate=rate),
            }
        )
    return pd.DataFrame(rows)
