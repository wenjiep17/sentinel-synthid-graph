# Methodology

## Research question and estimand

Given a chronologically arriving stream of credit applications, estimate whether a graph-temporal ranking model improves PR-AUC and fraud-value capture over a regularized tabular model on future applications, subject to a fixed manual-review capacity.

The unit of analysis is an application. The target is a simulated confirmed-fraud outcome; ranking occurs at application time. This design does not estimate causal effects and does not automate credit decisions.

## Synthetic data-generating process

Applications contain financial and credit-file signals plus four pseudonymous entity types: device, phone, address, and bank account. Legitimate applicants draw from broad entity pools. Fraudulent applications are assigned to latent rings whose members probabilistically reuse small pools of infrastructure. Evasion is modeled by occasional fresh entities and overlapping tabular distributions. Loss severity is tied to requested amount. The generator exposes prevalence, horizon, ring count, and label delay.

## Baseline

The baseline uses robust scaling, median imputation, class weighting, and L2-regularized logistic regression over application-only variables. It intentionally has no relational information.

## GTARP improved method

For entity `e` connected to an application at time `t`, GTARP computes a decayed risk message from outcomes resolved before `t`:

\[
m_e(t)=\frac{1}{|H_e(t)|}\sum_{j\in H_e(t)} y_j\exp\left[-\log(2)\frac{t-r_j}{h}\right],
\]

where `r_j` is the resolution time, `h` is the half-life, and `H_e(t)` excludes unresolved and future events. Aggregations across the four entity types are combined with label-free prior reuse, 30-day velocity, and overlap features. A class-balanced histogram gradient booster models nonlinear interactions; sigmoid calibration is learned inside training folds.

## Leakage controls

1. Rows are ordered by event time and stable application ID.
2. Splits are chronological, never random.
3. Entity counts are updated only after the current row is featurized.
4. Outcomes enter propagation history only after `event_time + label_delay`.
5. An absolute score threshold is chosen on validation data and frozen to measure calibration drift.
6. Fixed-capacity ranking uses the top configured fraction of test scores without accessing test labels.
7. Tests mutate future labels and verify prior features remain invariant.

## Evaluation

PR-AUC is primary because class imbalance makes accuracy uninformative. Secondary metrics are ROC-AUC, Brier score, expected calibration error, precision and recall at capacity, fraud-value capture, and expected cost. Capacity metrics select the top `k` scores in the evaluation batch without observing labels. Separately, the realized review rate and recall under the absolute validation-selected threshold reveal calibration or prevalence drift:

\[
C = c_{FP}\,FP + \sum_{i\in FN} L_i.
\]

A paired nonparametric bootstrap resamples test applications and reports a 95% interval for the difference in PR-AUC. The no-propagation ablation separates the contribution of risk messages from nonlinear entity-reuse features.

## Threats to validity

Synthetic results establish implementation behavior, not external validity. The generator can favor methods aligned with its assumptions. Entity resolution errors, concept drift, feedback loops, adverse action requirements, protected-class disparities, and strategic adaptation require separate real-data studies. The bootstrap treats applications as exchangeable; cluster bootstrap by fraud ring should be considered when governed ring labels are available.
