# Metric contract

## Experiment metrics

| Metric | Definition | Grain / interpretation |
|---|---|---|
| Assigned users | count of distinct assigned users | Experiment × arm; ITT denominator |
| Exposure rate | exposed users / assigned users | Diagnostic, never filter primary ITT by exposure |
| Purchase rate | users with at least one order / assigned | 7 calendar days |
| Activation rate | users with activation / assigned | 7 calendar days |
| Primary success | binary assigned user's designated primary event | Purchase except onboarding |
| Absolute lift | 100 × (p1 − p0) | Percentage points (pp) |
| Relative lift | 100 × (p1 / p0 − 1) | Percent; undefined at p0=0 |
| Net revenue | net order revenue after discount and refund | USD, integer source cents |
| Contribution | net revenue − net COGS − contact costs | USD; excludes overhead, shipping and ad spend |
| Contribution per user | sum contribution / assigned | USD per eligible randomized user |
| Refund risk | users with a refunded order / assigned | Not refund share of orders |
| CTR | clicks / impressions | Background media only |
| CPC | spend / clicks | Background media only |
| CPM | 1,000 × spend / impressions | Background media only |

Use ratios of summed counts, not averages of daily rates. Never calculate a blended primary conversion across different outcomes. Refunds are full and assumed restockable immediately; inventory recovery is simplified. No linked attribution means no ROAS or CPA from background ads.

## Inference

For group sizes n0 and n1, pooled p = (success0 + success1)/(n0 + n1). Under the null, z = (p1 − p0) / sqrt(p(1−p)(1/n0+1/n1)). The two-sided p-value uses the normal tail. Nominal 95% difference CI uses unpooled standard error sqrt(p0(1−p0)/n0 + p1(1−p1)/n1) times 1.96. Wald intervals are reasonable with these large counts, but poor for rare events or small samples. Holm orders p-values and adjusts sequentially with a monotonic running maximum of (m−rank+1) × p, capped at 1. Nominal CIs are not Holm-adjusted. SRM uses chi-square against equal expected counts. A nonsignificant SRM check does not prove valid randomization. Contribution uses Welch's two-sample CI on user-level values; refund uses a nominal unpooled proportion CI. Report full experiment population inference only; descriptive slices are not new tests.

Planning uses equal-arm normal approximation with p0 and p1=p0+MDE; n = [z(1−alpha/2) sqrt(2 pbar(1−pbar)) + z(power) sqrt(p0(1−p0)+p1(1−p1))]^2 / MDE^2, rounded up. Independent units and fixed-horizon design assumed.

## Uplift metrics

T-learner score = estimated P(purchase|X,T=1) − estimated P(purchase|X,T=0). Score is a model prediction, not an individually observed treatment effect. Features are pre-assignment; one fit per arm. For randomized propensity e=.5, heldout IPW signal z = Y × (T/e − (1−T)/(1−e)). A group average of z estimates its average treatment effect. The cumulative gain at fraction f is sum(z for top-ranked floor(f×N)) / N. The random baseline is f times full holdout gain. AUUC is the trapezoid area under that gain curve; Qini area is the trapezoid area between ranking and random curves, in this project's scaling (other libraries use other definitions).

The top20 policy vs random same-coverage contrast per eligible user is mean((selected − coverage) × z), multiplied by 1,000 for incremental purchases per 1,000 eligible. Its reported 95% interval uses an approximate normal standard error of the contrast. This treats the trained ranking as fixed; ignores training/split/threshold uncertainty and is not adjusted for further exploratory choices. Rankings are not optimized for profit or fairness. A future randomized policy trial is required.
