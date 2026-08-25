# Sentinel-SynthID Graph

Reproducible research prototype for **early detection of coordinated synthetic-identity credit application fraud**. The project studies one narrow question: can leakage-safe, time-aware relational evidence improve detection of fraud rings over a strong tabular baseline when labels are delayed and fraud prevalence is low?

The repository generates a privacy-safe synthetic application stream, compares a regularized logistic-regression baseline with **GTARP** (Graph-Temporal Adaptive Risk Propagation), evaluates operational and statistical performance, and writes a complete experiment bundle.

## Research contribution

GTARP combines (1) recency-decayed risk messages from previously resolved applications, (2) label-free entity velocity and reuse signals, (3) cross-entity consistency features, and (4) a calibrated nonlinear learner. Every feature for an application at time `t` uses only information available before `t`; a configurable resolution delay simulates delayed fraud outcomes.

This is a research prototype, not a production credit-decision system. It uses no real personal data and must not be used to make lending decisions.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .[dev]
sentinel-synthid run --config configs/fast.yaml
pytest -q
```

Full experiment:

```bash
sentinel-synthid run --config configs/default.yaml
```

Outputs are written to `artifacts/<run_id>/`: resolved configuration, dataset fingerprint, metrics, predictions, bootstrap confidence intervals, threshold table, figures, and a machine-readable run manifest.

## Reproduce with Docker

```bash
docker build -t sentinel-synthid .
docker run --rm -v "$PWD/artifacts:/app/artifacts" sentinel-synthid
```

## Evaluation design

- Chronological 60/20/20 train/validation/test split.
- Absolute threshold selected **only on validation data**; fixed-capacity Top-K metrics use test scores but never test labels.
- Test metrics: PR-AUC, ROC-AUC, Brier score, expected calibration error, recall at review capacity, precision, fraud value capture, and expected dollar cost.
- Paired bootstrap confidence interval for test PR-AUC improvement.
- Ablation comparing baseline, GTARP without risk propagation, and full GTARP.
- Deterministic runs controlled by one seed and fingerprinted inputs/configuration.

## Repository map

```text
configs/                 experiment configurations
docs/                    methodology, data card, model card, governance
paper/                   manuscript-style research note
scripts/                 one-command reproduction entry point
src/sentinel_synthid/    generator, features, models, evaluation, orchestration
tests/                   leakage, determinism, metrics, and smoke tests
```

See [docs/methodology.md](docs/methodology.md) for the estimand, equations, leakage controls, and limitations, and [docs/public_interest.md](docs/public_interest.md) for the U.S. public-interest rationale and official sources.

## Scope and responsible use

The model ranks applications for human review; it does not recommend approval or denial. Synthetic identity generation intentionally excludes protected attributes. Before any real-world study, institutions must perform legal review, fairness assessment using appropriately governed data, model-risk validation, security testing, and drift monitoring.

## License

Apache-2.0. Cite using `CITATION.cff`.
