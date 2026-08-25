from sentinel_synthid.data import dataset_fingerprint, generate_applications


def test_generator_is_deterministic():
    cfg = {"n_applications": 100, "fraud_rate": 0.1, "n_rings": 3, "start_date": "2024-01-01", "days": 30}
    assert dataset_fingerprint(generate_applications(cfg, 7)) == dataset_fingerprint(generate_applications(cfg, 7))


def test_generator_schema_and_order():
    cfg = {"n_applications": 100, "fraud_rate": 0.1, "n_rings": 3, "start_date": "2024-01-01", "days": 30}
    df = generate_applications(cfg, 8)
    assert df.event_time.is_monotonic_increasing
    assert set(df.fraud_label.unique()) <= {0, 1}
    assert (df.fraud_loss[df.fraud_label == 0] == 0).all()
