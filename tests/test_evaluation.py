import numpy as np

from sentinel_synthid.evaluation import metrics, threshold_at_capacity


def test_capacity_threshold_and_metrics():
    y = np.array([0, 0, 1, 1])
    score = np.array([0.1, 0.2, 0.8, 0.9])
    threshold = threshold_at_capacity(score, 0.5)
    result = metrics(y, score, np.array([0, 0, 100, 100]), threshold)
    assert result["recall_at_capacity"] == 1.0
    assert result["precision"] == 1.0
