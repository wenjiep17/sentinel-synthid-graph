#!/usr/bin/env sh
set -eu
python -m pip install -e .
sentinel-synthid run --config configs/default.yaml
