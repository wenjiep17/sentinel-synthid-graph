from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn

from .config import stable_hash
from .data import dataset_fingerprint, generate_applications
from .evaluation import capacity_curve, metrics, paired_bootstrap_pr_auc, threshold_at_capacity
from .features import (
    GRAPH_FEATURES,
    TABULAR_FEATURES,
    add_tabular_features,
    temporal_graph_features,
)
from .models import baseline_model, gtarp_model, predict_score
from .split import chronological_split


def _json(path: Path, value: object):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run_experiment(cfg: dict) -> Path:
    seed = int(cfg["seed"])
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + stable_hash(cfg)[:8]
    out = Path(cfg["output_dir"]) / run_id
    out.mkdir(parents=True, exist_ok=False)
    _json(out / "resolved_config.json", cfg)

    df = add_tabular_features(generate_applications(cfg["data"], seed))
    split = chronological_split(df, cfg["split"]["train_fraction"], cfg["split"]["validation_fraction"])
    graph = temporal_graph_features(
        df, cfg["data"]["label_delay_days"], cfg["model"]["risk_half_life_days"], True
    )
    no_risk = temporal_graph_features(
        df, cfg["data"]["label_delay_days"], cfg["model"]["risk_half_life_days"], False
    )
    base_x = df[TABULAR_FEATURES]
    full_x = pd.concat([base_x.reset_index(drop=True), graph[GRAPH_FEATURES]], axis=1)
    ablate_x = pd.concat([base_x.reset_index(drop=True), no_risk[GRAPH_FEATURES]], axis=1)
    y = df["fraud_label"].to_numpy()
    masks = {name: (split == name).to_numpy() for name in ["train", "validation", "test"]}

    baseline = baseline_model(TABULAR_FEATURES, seed).fit(base_x[masks["train"]], y[masks["train"]])
    improved = gtarp_model(seed, cfg["model"]["max_iter"]).fit(full_x[masks["train"]], y[masks["train"]])
    ablated = gtarp_model(seed, cfg["model"]["max_iter"]).fit(ablate_x[masks["train"]], y[masks["train"]])
    models = {"baseline_logistic": (baseline, base_x), "gtarp_no_propagation": (ablated, ablate_x), "gtarp_full": (improved, full_x)}

    results, prediction_frames = {}, []
    e = cfg["evaluation"]
    for name, (model, x) in models.items():
        val_score = predict_score(model, x[masks["validation"]])
        threshold = threshold_at_capacity(val_score, e["review_rate"])
        test_score = predict_score(model, x[masks["test"]])
        results[name] = metrics(
            y[masks["test"]], test_score, df.loc[masks["test"], "fraud_loss"], threshold,
            e["false_positive_cost"], e["missed_fraud_multiplier"], review_rate=e["review_rate"]
        )
        prediction_frames.append(pd.DataFrame({
            "application_id": df.loc[masks["test"], "application_id"].values,
            "model": name, "score": test_score, "label": y[masks["test"]],
            "selected_by_frozen_validation_threshold": test_score >= threshold,
        }))

    preds = pd.concat(prediction_frames, ignore_index=True)
    wide = preds.pivot(index="application_id", columns="model", values="score")
    test_y = df.loc[masks["test"], ["application_id", "fraud_label"]].set_index("application_id").loc[wide.index, "fraud_label"]
    bootstrap = paired_bootstrap_pr_auc(test_y, wide["baseline_logistic"], wide["gtarp_full"], e["bootstrap_iterations"], seed)
    curve = capacity_curve(
        y[masks["test"]], wide.loc[df.loc[masks["test"], "application_id"], "gtarp_full"].to_numpy(),
        df.loc[masks["test"], "fraud_loss"].to_numpy(), np.linspace(0.01, 0.10, 10),
        e["false_positive_cost"], e["missed_fraud_multiplier"]
    )

    _json(out / "metrics.json", results)
    _json(out / "bootstrap.json", bootstrap)
    _json(out / "data_manifest.json", {
        "rows": len(df), "columns": list(df.columns), "fingerprint_sha256": dataset_fingerprint(df),
        "split_counts": split.value_counts().to_dict(), "fraud_rate": float(df.fraud_label.mean()),
        "synthetic_only": True,
    })
    preds.to_csv(out / "test_predictions.csv", index=False)
    curve.to_csv(out / "capacity_curve.csv", index=False)
    joblib.dump({"model": improved, "features": list(full_x.columns)}, out / "gtarp_model.joblib")
    _json(out / "run_manifest.json", {
        "run_id": run_id, "python": sys.version, "platform": platform.platform(),
        "numpy": np.__version__, "pandas": pd.__version__, "sklearn": sklearn.__version__,
        "config_hash": stable_hash(cfg), "status": "completed",
    })

    fig, ax = plt.subplots(figsize=(7, 4.5))
    names = list(results)
    ax.bar(names, [results[n]["pr_auc"] for n in names], color=["#78909c", "#5c6bc0", "#00897b"])
    ax.set_ylabel("Test PR-AUC")
    ax.set_title("Chronological holdout performance")
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(out / "pr_auc_comparison.png", dpi=160)
    plt.close(fig)
    return out
