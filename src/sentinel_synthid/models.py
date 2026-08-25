from __future__ import annotations

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import RobustScaler


def baseline_model(features: list[str], seed: int):
    prep = ColumnTransformer(
        [("numeric", Pipeline([("impute", SimpleImputer()), ("scale", RobustScaler())]), features)]
    )
    return Pipeline(
        [("prep", prep), ("model", LogisticRegression(max_iter=500, class_weight="balanced", random_state=seed))]
    )


def gtarp_model(seed: int, max_iter: int):
    base = HistGradientBoostingClassifier(
        learning_rate=0.055,
        max_iter=max_iter,
        max_leaf_nodes=24,
        min_samples_leaf=25,
        l2_regularization=1.5,
        class_weight="balanced",
        random_state=seed,
    )
    # Sigmoid calibration is stable for low-prevalence validation folds.
    return CalibratedClassifierCV(base, method="sigmoid", cv=3)


def predict_score(model, x) -> np.ndarray:
    return model.predict_proba(x)[:, 1]
