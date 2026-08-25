from __future__ import annotations

from collections import defaultdict, deque

import numpy as np
import pandas as pd

from .data import ENTITY_COLUMNS

TABULAR_FEATURES = [
    "account_age_months", "annual_income", "requested_amount", "email_age_months",
    "bureau_trade_count", "inquiries_30d", "ip_distance_km", "income_round_flag",
    "request_income_ratio", "thin_file_flag",
]
GRAPH_FEATURES = [
    "entity_prior_count", "entity_recent_30d", "entity_distinct_apps",
    "max_entity_reuse", "mean_entity_reuse", "risk_message_max", "risk_message_mean",
    "risky_entity_count", "cross_entity_overlap",
]


def add_tabular_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["request_income_ratio"] = out["requested_amount"] / out["annual_income"].clip(lower=1)
    out["thin_file_flag"] = (out["bureau_trade_count"] <= 2).astype(int)
    return out


def temporal_graph_features(
    df: pd.DataFrame,
    label_delay_days: int,
    half_life_days: float,
    include_risk: bool = True,
) -> pd.DataFrame:
    """Create strictly backward-looking entity features in one chronological pass."""
    ordered = df.sort_values(["event_time", "application_id"])
    history: dict[str, deque] = defaultdict(deque)
    all_count: dict[str, int] = defaultdict(int)
    risk_events: dict[str, deque] = defaultdict(deque)
    rows = []
    half_life = max(float(half_life_days), 1e-6)
    delay = pd.Timedelta(days=int(label_delay_days))

    # Pending labels become usable only after their resolution time.
    pending: deque = deque()
    for row in ordered.itertuples(index=False):
        now = row.event_time
        while pending and pending[0][0] <= now:
            resolved_at, label, keys = pending.popleft()
            for key in keys:
                risk_events[key].append((resolved_at, label))

        keys = [f"{col}:{getattr(row, col)}" for col in ENTITY_COLUMNS]
        counts, recent, messages, risky = [], [], [], []
        for key in keys:
            dq = history[key]
            cutoff = now - pd.Timedelta(days=30)
            while dq and dq[0] < cutoff:
                dq.popleft()
            counts.append(all_count[key])
            recent.append(len(dq))
            vals = []
            if include_risk:
                for resolved_at, label in risk_events[key]:
                    age = max((now - resolved_at).total_seconds() / 86400.0, 0.0)
                    vals.append(label * np.exp(-np.log(2) * age / half_life))
            msg = float(np.mean(vals)) if vals else 0.0
            messages.append(msg)
            risky.append(int(msg >= 0.20))

        rows.append(
            {
                "application_id": row.application_id,
                "entity_prior_count": sum(counts),
                "entity_recent_30d": sum(recent),
                "entity_distinct_apps": sum(c > 0 for c in counts),
                "max_entity_reuse": max(counts),
                "mean_entity_reuse": float(np.mean(counts)),
                "risk_message_max": max(messages),
                "risk_message_mean": float(np.mean(messages)),
                "risky_entity_count": sum(risky),
                "cross_entity_overlap": sum(c > 1 for c in counts) / len(keys),
            }
        )
        for key in keys:
            all_count[key] += 1
            history[key].append(now)
        pending.append((now + delay, row.fraud_label, keys))

    feature_df = pd.DataFrame(rows).set_index("application_id")
    return feature_df.loc[df["application_id"]].reset_index()
