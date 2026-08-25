# Data Card

## Dataset

Entirely synthetic event-level credit applications produced at runtime. No source data, personal data, or reconstructed individual records are included.

## Intended use

Reproducible study of leakage-safe graph-temporal fraud ranking, delayed labels, operational review constraints, and model calibration.

## Fields

- Pseudonymous identifiers: application, device, phone, address, bank.
- Application signals: account and email age, income, amount, bureau depth, inquiries, IP-distance proxy, rounding flag.
- Research-only outcomes: fraud label, simulated loss, latent ring ID.

`ring_id` is never used as a model feature. Protected attributes and direct proxies such as name, ZIP code, race, ethnicity, sex, disability, and national origin are deliberately absent.

## Known limitations

The generator is stylized and cannot represent the full U.S. credit ecosystem. Synthetic absence of protected attributes does not demonstrate fairness: relational variables can create proxy effects in real data. Values are suitable for method validation only.
