from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml


def load_config(path: str | Path) -> dict:
    with Path(path).open("r", encoding="utf-8") as handle:
        cfg = yaml.safe_load(handle)
    required = {"seed", "data", "split", "model", "evaluation", "output_dir"}
    missing = required - set(cfg)
    if missing:
        raise ValueError(f"Missing configuration sections: {sorted(missing)}")
    if cfg["split"]["train_fraction"] + cfg["split"]["validation_fraction"] >= 1:
        raise ValueError("Train plus validation fraction must be below 1")
    return cfg


def stable_hash(value: object) -> str:
    raw = json.dumps(value, sort_keys=True, default=str).encode()
    return hashlib.sha256(raw).hexdigest()
