# Simulated decision memo

**Audience:** Growth, Product and Merchandising leads. **Evidence:** generated data only.

| Decision | Evidence | Next experiment / action |
|---|---|---|
| Campaign candidate | +2.15 pp purchase, +$0.52 contribution/user; refund upper CI near 0.50 pp | Replicate on a new cohort; power refund guardrail; compare uplift-ranked vs randomly selected audiences at equal coverage |
| Landing candidate | +2.48 pp purchase and +$0.94 contribution/user | Replicate and check performance by device; monitor page latency and checkout failures |
| Onboarding hold | +1.70 pp activation; contribution lower CI -$0.46/user | Test later purchase/retention and powered financial guardrail before rollout |
| Promotion hold | +4.53 pp purchase but -$3.24 contribution/user; refund +0.94 pp | Test smaller discounts and margin-aware eligibility; track substitution, refund and full fulfillment cost |

The campaign model's estimated top20 policy gain relative to random coverage is 18.13 incremental conversions per 1,000 eligible (nominal CI 11.41–24.84); not revenue realized. Use a future, pre-specified randomized policy test to prove incremental contribution after contact costs, with demographic/privacy safeguards and a permanent control. Do not select cutoff by repeatedly inspecting the holdout.

## Measurement checklist before any deployment

1. Establish unique user identity, stable assignment, logging reliability and exposure timing.
2. Agree a single primary KPI, guardrail margins, sample sizes and fixed analysis horizon.
3. Validate SRM, sample balance, instrumentation and missingness; check for interference and repeat users.
4. Reconcile order/refund economics with Finance, define attribution separately and add fulfillment costs.
5. Replicate results and monitor long-term cohort outcomes, drift and fairness. Use rollback criteria and gradual exposure.
