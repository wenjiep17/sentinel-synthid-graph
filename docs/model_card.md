# Model Card: GTARP

## Purpose

Rank suspicious credit applications for investigator review by combining current application features with strictly prior entity history.

## Out-of-scope uses

Loan approval/denial, adverse action, law-enforcement referral, identity attribution, or any fully automated consequential decision.

## Training and calibration

Chronological training subset only. A histogram gradient booster is class-balanced and sigmoid-calibrated through internal folds. The operational threshold is fixed on the chronological validation set at a configured review rate.

## Performance reporting

Each run emits full test metrics, predictions, capacity curve, bootstrap interval, resolved configuration, and environment manifest. Report all three model variants and uncertainty; do not report only the best seed.

## Risks and controls

- Entity-resolution mistakes can contaminate neighborhoods: require provenance and dispute workflows.
- Risk propagation can amplify historical bias: cap messages, audit subgroups on governed real data, and retain human review.
- Fraud drift reduces recall: monitor score/prevalence/calibration drift and trigger validation.
- Delayed labels cause stale evidence: test sensitivity to delay and half-life.
- Scores are not probabilities of criminal intent and must not be represented as such.
