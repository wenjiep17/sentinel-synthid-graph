# Early Detection of Coordinated Synthetic-Identity Fraud with Delayed Graph Signals

## Abstract

Coordinated synthetic-identity fraud is difficult to identify from individual credit applications because marginal attributes may appear plausible while infrastructure is reused across a ring. This reproducible prototype evaluates a leakage-safe graph-temporal method under delayed outcomes and a constrained review budget. It compares regularized logistic regression, a nonlinear reuse-only ablation, and Graph-Temporal Adaptive Risk Propagation (GTARP) on a controlled synthetic application stream. The protocol emphasizes prospective splitting, calibration, operational cost, uncertainty, and auditable artifacts.

## Hypotheses

- H1: Full GTARP produces higher future PR-AUC than the application-only baseline.
- H2: Risk propagation adds value beyond label-free entity reuse features.
- H3: Higher discrimination translates into higher captured fraud value at fixed review capacity.

## Experimental protocol

Run the default configuration without changing the seed, then repeat with at least five preregistered seeds. Treat seed-level results as replications. Report the paired bootstrap interval within each holdout and the distribution across seeds. Sensitivity analyses should vary fraud prevalence, outcome delay, risk half-life, ring reuse probability, and review capacity.

## Reproducibility checklist

- Code, configuration, dependency pins, container recipe, and deterministic generator included.
- No private data or inaccessible preprocessing step.
- Chronological split and delayed outcome availability implemented.
- Validation-only threshold selection.
- Baseline, ablation, improved method, uncertainty, calibration, and cost metrics.
- Machine-readable manifests and row-level test predictions.

## Interpretation boundary

Positive synthetic results support the algorithmic hypothesis under the stated data-generating process. They do not establish effectiveness, fairness, compliance, or safety in a live financial institution. Those claims require governed multi-institution validation and prospective monitoring.
