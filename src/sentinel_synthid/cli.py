from __future__ import annotations

import argparse
import json

from .config import load_config
from .experiment import run_experiment


def main():
    parser = argparse.ArgumentParser(description="Sentinel-SynthID reproducible experiments")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run the complete experiment")
    run.add_argument("--config", required=True)
    args = parser.parse_args()
    if args.command == "run":
        out = run_experiment(load_config(args.config))
        metrics = json.loads((out / "metrics.json").read_text())
        print(json.dumps({"artifact_directory": str(out), "metrics": metrics}, indent=2))


if __name__ == "__main__":
    main()
