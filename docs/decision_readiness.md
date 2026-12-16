# Decision readiness and prospective sample planning

The original fixed-horizon analyses and decision rules remain unchanged. This additional audit answers three separate questions: whether the randomized data reconcile, whether the pre-specified design checks are clear, and what the team should do next.

## Diagnostics

- All-assignment SRM uses the planned probability, not the observed arm fraction. It remains separate from the mature-outcome population.
- Mature control and treatment totals must reconcile with the primary analysis; the audit flags incomplete observation windows and samples below the pre-planned per-arm minimum.
- Standardized mean differences compare pre-assignment numeric covariates and one-hot category indicators by randomized arm. An absolute SMD of 0.1 is a conventional screening threshold used here illustratively; it is not a hypothesis test and does not establish randomization integrity.
- “Design checks clear” is not permission to ship. Guardrails remain nominal screens; independent confirmation, instrumentation review, privacy and formal guardrail planning precede real deployment.

## Perspective before launch

Use the planning sensitivity grid to compare 0.5x, 1x and 1.5x the original MDE at 80% and 90% power with family alpha 0.05/4. The grid assumes 1,000 eligible users per day **per experiment**, constant traffic, equal allocation, immediate enrollment and no attrition; it adds six calendar days to the last enrollment day to complete a seven-day observation window. It does not include weekends, ramp-up, missing data, guardrail power or operational delays. This is a prospective normal-approximation calculation, not retrospective observed power. Do not choose MDE or stop the experiment based on significance.

## Outputs

- [Decision readiness](../reports/decision_readiness.csv)
- [Pre-assignment covariate balance](../reports/baseline_balance.csv)
- [Sample size sensitivity](../reports/planning_sensitivity.csv)
- [Re-run test log](../reports/validation_2026-12-16.txt)

The data and economics remain entirely fictional. The readiness audit does not claim observed real-world incremental revenue or production releases.
