# Project 05 | A/B Testing & Uplift Analysis

**Python · Statistics · Experimentation · SQL · Power BI**

An end-to-end experimentation analytics portfolio for a fictional omnichannel e-commerce business. The project evaluates campaign targeting, landing page optimization, onboarding and promotional offers, then estimates heterogeneous treatment effects to prioritize campaign audiences.

> **Data disclosure:** Every record and analytical result in this repository is synthetic, generated with a fixed random seed. No actual company, customer, advertising platform or production experiment is represented.

## Business objective

Growth and product teams need to decide which interventions deserve further investment. The decision framework combines randomized intention-to-treat (ITT) analysis, sample-ratio checks, multiple-testing correction, contribution and refund guardrails, and a held-out uplift targeting evaluation.

## Executive scorecard

| Experiment | Primary metric | Control | Treatment | Absolute lift | Holm-adjusted p | Contribution change / user | Simulated decision |
|---|---|---:|---:|---:|---:|---:|---|
| Campaign targeting | Purchase | 11.55% | 13.70% | +2.15 pp | 0.0000016 | +$0.52 | Candidate |
| Landing page | Purchase | 14.33% | 16.81% | +2.48 pp | 0.0000303 | +$0.94 | Candidate |
| Onboarding | Activation | 32.04% | 33.74% | +1.70 pp | 0.0221 | -$0.06 | Hold |
| Promotion | Purchase | 15.35% | 19.87% | +4.53 pp | <0.000001 | -$3.24 | Hold |

*All figures are simulated. Each rate uses all randomized users in its experiment and arm; decisions include nominal guardrail screening, not confirmatory noninferiority tests.*

![Simulated experiment scorecard](assets/experiment_dashboard.png)

The promotion generates the largest conversion gain but reduces contribution and increases refund risk. Onboarding improves activation, but the contribution interval cannot rule out a material loss. Campaign targeting and landing page qualify for further validation under the simulated decision rules, not immediate production rollout.

## Incremental targeting

A logistic T-learner estimates purchase probability under each arm from pre-assignment features. A 60/40 user-level split separates 14,400 training users and 9,600 holdout users. The top 20% of holdout scores show estimated uplift of 11.46 percentage points versus 0.13 pp in the remaining 80%. Compared with random targeting at the same coverage, the ranking estimates **18.13 additional conversions per 1,000 eligible users** (approximate nominal 95% interval: 11.41–24.84). These are simulated inverse-propensity estimates, not realized business impact.

![Holdout targeting evaluation](assets/uplift_dashboard.png)

## Architecture

![Architecture](assets/architecture.png)

The warehouse uses conformed date, channel, experiment and user dimensions with assignment, event, order and daily advertising facts. SQL aggregates outcomes to a single row per randomized user before joining facts to prevent fan-out. See the [star schema](assets/star_schema.png) and [data contract](docs/data_dictionary.md).

| Dataset | Grain | Rows |
|---|---|---:|
| Assignments / users | One randomized user | 74,000 each |
| Events | One event | 101,488 |
| Orders | One order | 10,433 |
| Background paid media | Day × paid channel | 84 |

## Reproduce locally

Use Python 3.10+ and a terminal from the repository root.

    python -m pip install -r requirements.txt
    python -m src.generate
    python -m src.pipeline
    python -m src.experiment
    python -m src.uplift
    python -m src.readiness
    python -m unittest discover -v
    python -m src.visualize

The SQL pipeline runs in SQLite with no external credentials. Generated raw CSVs, analysis marts and reports are included. Exact tested package versions are in requirements-tested.txt. For Colab, open the notebooks in order; upload this ZIP when the setup cell requests it.

## Decision readiness & experiment planning

A separate audit reconciles all assigned users with mature outcome counts, checks all-assignment SRM, compares pre-assignment covariates using standardized mean differences, and verifies the pre-planned sample target. A prospective sensitivity grid compares 80%/90% power and multiple MDE scenarios. Design checks clear does not imply a production rollout.

| Resource | Purpose |
|---|---|
| [Decision readiness](reports/decision_readiness.csv) | Sample, maturity, SRM, covariate balance and next action |
| [Sample-size scenarios](reports/planning_sensitivity.csv) | Prospective sizing and illustrative enrollment duration |
| [Baseline balance](reports/baseline_balance.csv) | Covariate diagnostic, not a significance test |
| [Validation log](reports/validation_2026-12-16.txt) | Fresh local end-to-end test run |
| [Decision readiness methodology](docs/decision_readiness.md) | Assumptions and safeguards |
| [Interview walkthrough (Vietnamese)](docs/interview_walkthrough_VI.md) | 12 questions, exercises and honest CV framing |

## Repository contents

| Path | Purpose |
|---|---|
| data/raw | Synthetic dimensions, randomized assignments, events, orders and media |
| data/processed | User-grain outcome mart, arm summaries, uplift holdout |
| sql | DDL, aggregation views and analytical queries |
| src | Reproducible generation, warehouse, statistics, modeling and charts |
| notebooks | Executable Colab-ready analysis |
| tests | Automated warehouse, statistics and leakage checks |
| reports | Computed CSV outputs and test logs |
| powerbi | DAX measure definitions and original report layout |
| docs | Business case, KPI contract, data model and recommendations |
| assets | Architecture, schema and rendered analytical dashboards |

## Methodology and validation

- Randomized independent user populations, 50/50 assignment probability, seven calendar days of follow-up with complete observation.
- Two-sided pooled proportion tests; nominal 95% unpooled Wald intervals; Holm adjustment across four primary hypotheses.
- Sample-ratio mismatch screening at p < 0.001; planned sample sizes use 80% power and Bonferroni alpha 0.0125.
- Contribution includes net sales less COGS and incremental contact costs; refund risk is measured per randomized user.
- Held-out IPW uplift evaluation uses known experimental propensity 0.5. Qini and AUUC scaling is explicitly defined in the [KPI contract](docs/kpi_definitions.md).
- Python pipeline and SQLite queries executed; automated checks and reconciliation results are in [test log](reports/test_results.txt). Power BI definitions are supplied as implementation specifications, not a tested PBIX.

## Business recommendations and limitations

Review the [business case](docs/business_case.md) and [decision memo](docs/recommendations.md). The generator intentionally contains heterogeneous effects and simplified customer economics. The analysis does not capture long-term retention, fulfillment costs, real-world interference, attribution, or production deployment. Background ad aggregates are not linked to experimental revenue; ROAS must not be calculated from these files. Nominal confidence intervals and guardrails do not establish familywise-adjusted confidence or formal noninferiority. Holdout targeting intervals are approximate and do not include uncertainty from model training. A real deployment requires independent validation, guardrail power, privacy review and monitoring.

