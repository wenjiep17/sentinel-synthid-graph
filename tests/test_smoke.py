from pathlib import Path

from sentinel_synthid.config import load_config
from sentinel_synthid.experiment import run_experiment


def test_end_to_end(tmp_path: Path):
    cfg = load_config("configs/fast.yaml")
    cfg["data"]["n_applications"] = 700
    cfg["evaluation"]["bootstrap_iterations"] = 5
    cfg["model"]["max_iter"] = 25
    cfg["output_dir"] = str(tmp_path)
    out = run_experiment(cfg)
    assert (out / "metrics.json").exists()
    assert (out / "run_manifest.json").exists()
    assert (out / "test_predictions.csv").exists()
