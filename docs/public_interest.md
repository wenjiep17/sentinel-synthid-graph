# U.S. Public-Interest Rationale

## Why this narrow problem matters

Synthetic-identity fraud combines real and fictitious identity information to create a new identity, establish creditworthiness, and later extract value. The Federal Reserve has noted that this pattern can evade conventional identity-verification and credit-screening processes and can create burdens for people whose Social Security numbers are incorporated into a synthetic identity. The Government Accountability Office (GAO) has documented consequences for financial institutions, government programs, and individuals.

The national relevance is therefore not limited to one lender's loss rate. Better detection methods can support:

1. resilience and integrity of U.S. consumer-credit and payment systems;
2. protection of consumers whose identifiers or credit files may be affected;
3. more efficient allocation of scarce fraud-investigation capacity; and
4. reusable, auditable methods for studying coordinated fraud without distributing sensitive applicant records.

The project deliberately addresses only the technical research question of prospective application ranking. It does not claim that a synthetic experiment proves deployment effectiveness, and it does not automate credit decisions.

## Connection between the need and the research design

| Documented challenge | Prototype response |
| --- | --- |
| Synthetic identities can evade application-level screening | Model reuse relationships across device, phone, address, and bank entities |
| Fraud may mature over time before loss is recognized | Simulate chronological applications, delayed outcomes, and decaying risk evidence |
| Investigators have limited capacity | Select thresholds under a fixed validation review budget and report recall/value capture |
| Sensitive financial data constrain reproducible research | Generate controlled, privacy-safe synthetic data with no real personal information |
| Relational models may amplify historical errors | Enforce time-safe features, calibration, ablation, governance gates, and human review |

## Official sources

- Board of Governors of the Federal Reserve System, “Federal Reserve System white paper examines the effects of synthetic identity payments fraud” (2019): https://www.federalreserve.gov/newsevents/pressreleases/other20190709a.htm
- U.S. Government Accountability Office, *Highlights of a Forum: Combating Synthetic Identity Fraud*, GAO-17-708SP (2017): https://www.gao.gov/products/gao-17-708sp
- Federal Reserve interagency guidance, *Authentication and Access to Financial Institution Services and Systems* (2021): https://www.federalreserve.gov/frrs/guidance/authentication-and-access-to-financial-institution-services-and-systems-interagency-guidance.htm
- Federal Trade Commission, *Fair Credit Reporting Act: Identity Theft Rules*: https://www.ftc.gov/legal-library/browse/rules/fair-credit-reporting-act-identity-theft-rules

Historical loss estimates in the GAO forum reflect expert statements reported at that time; this repository does not extrapolate them to current losses.
