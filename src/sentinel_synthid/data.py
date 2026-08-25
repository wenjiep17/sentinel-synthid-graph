from __future__ import annotations

import numpy as np
import pandas as pd

ENTITY_COLUMNS = ["device_id", "phone_id", "address_id", "bank_id"]


def generate_applications(cfg: dict, seed: int) -> pd.DataFrame:
    """Generate a chronological, privacy-safe credit application stream.

    Fraud rings reuse infrastructure with imperfect overlap. No row or identifier
    corresponds to a person, address, device, or account in the real world.
    """
    rng = np.random.default_rng(seed)
    n = int(cfg["n_applications"])
    days = int(cfg["days"])
    rate = float(cfg["fraud_rate"])
    n_rings = int(cfg["n_rings"])
    timestamps = pd.Timestamp(cfg["start_date"]) + pd.to_timedelta(
        np.sort(rng.integers(0, days * 24 * 60, n)), unit="m"
    )
    is_fraud = rng.random(n) < rate
    ring_ids = np.where(is_fraud, rng.integers(0, n_rings, n), -1)

    # Legitimate populations are broad; fraud rings draw from small shared pools.
    pools = {"device": n // 2, "phone": int(n * 0.78), "address": n // 3, "bank": n // 2}
    entities: dict[str, np.ndarray] = {}
    for kind, size in pools.items():
        legitimate = rng.integers(0, max(size, 2), n)
        ring_local = rng.integers(0, 4 if kind != "address" else 3, n)
        ring_entity = size + np.maximum(ring_ids, 0) * 5 + ring_local
        # Evasion: some fraudulent applications use fresh infrastructure.
        shared = is_fraud & (rng.random(n) < (0.82 if kind in {"device", "address"} else 0.68))
        values = np.where(shared, ring_entity, legitimate)
        entities[f"{kind}_id"] = np.char.add(f"{kind[:2]}_", values.astype(str))

    age_months = np.clip(rng.gamma(2.8, 30, n), 1, 360)
    income = np.clip(rng.lognormal(np.log(62000), 0.55, n), 9000, 350000)
    requested = np.clip(rng.lognormal(np.log(9000), 0.8, n), 500, 75000)
    email_age = np.clip(rng.gamma(2.2, 24, n), 0, 240)
    bureau_depth = np.clip(rng.poisson(7, n), 0, 30)
    inquiry_30d = np.clip(rng.poisson(1.1, n), 0, 12)
    ip_distance = np.clip(rng.exponential(90, n), 0, 2000)

    # Fraud changes distributions but keeps substantial class overlap.
    email_age = np.where(is_fraud, email_age * rng.uniform(0.05, 0.55, n), email_age)
    bureau_depth = np.where(is_fraud, np.maximum(0, bureau_depth - rng.integers(1, 7, n)), bureau_depth)
    inquiry_30d = np.where(is_fraud, inquiry_30d + rng.poisson(2.8, n), inquiry_30d)
    requested = np.where(is_fraud, requested * rng.uniform(1.05, 2.2, n), requested)
    ip_distance = np.where(is_fraud, ip_distance + rng.exponential(250, n), ip_distance)
    stated_income_round = (income % 10000 < 350).astype(int)
    stated_income_round = np.where(is_fraud & (rng.random(n) < 0.5), 1, stated_income_round)
    loss = np.where(is_fraud, requested * rng.uniform(0.35, 0.95, n), 0.0)

    df = pd.DataFrame(
        {
            "application_id": [f"app_{i:07d}" for i in range(n)],
            "event_time": timestamps,
            **entities,
            "account_age_months": age_months,
            "annual_income": income,
            "requested_amount": requested,
            "email_age_months": email_age,
            "bureau_trade_count": bureau_depth,
            "inquiries_30d": inquiry_30d,
            "ip_distance_km": ip_distance,
            "income_round_flag": stated_income_round,
            "fraud_label": is_fraud.astype(int),
            "fraud_loss": loss,
            "ring_id": ring_ids,
        }
    )
    return df.sort_values(["event_time", "application_id"]).reset_index(drop=True)


def dataset_fingerprint(df: pd.DataFrame) -> str:
    hashed = pd.util.hash_pandas_object(df, index=True).values
    return __import__("hashlib").sha256(hashed.tobytes()).hexdigest()
