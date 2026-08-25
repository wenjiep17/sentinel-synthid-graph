import pandas as pd

from sentinel_synthid.features import temporal_graph_features


def test_future_label_cannot_change_past_features():
    base = pd.DataFrame({
        "application_id": ["a", "b"],
        "event_time": pd.to_datetime(["2024-01-01", "2024-01-02"]),
        "device_id": ["d1", "d1"], "phone_id": ["p1", "p2"],
        "address_id": ["a1", "a2"], "bank_id": ["b1", "b2"],
        "fraud_label": [0, 1],
    })
    altered = base.copy()
    altered.loc[1, "fraud_label"] = 0
    x1 = temporal_graph_features(base, 7, 30)
    x2 = temporal_graph_features(altered, 7, 30)
    pd.testing.assert_series_equal(x1.iloc[0], x2.iloc[0])


def test_label_delay_blocks_immediate_propagation():
    df = pd.DataFrame({
        "application_id": ["a", "b"],
        "event_time": pd.to_datetime(["2024-01-01", "2024-01-02"]),
        "device_id": ["d1", "d1"], "phone_id": ["p1", "p2"],
        "address_id": ["a1", "a2"], "bank_id": ["b1", "b2"],
        "fraud_label": [1, 0],
    })
    x = temporal_graph_features(df, 7, 30)
    assert x.loc[1, "risk_message_max"] == 0
    assert x.loc[1, "max_entity_reuse"] == 1
