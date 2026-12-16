"""Experiment planning and decision-readiness audit.

A prospective sensitivity grid is not observed/post-hoc power. Readiness
flags are conservative diagnostics, not confirmatory statistical tests.
"""
from pathlib import Path
import math
import numpy as np
import pandas as pd
from src.experiment import sample_per_arm, srm

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ['prior_sessions_30d', 'prior_orders_90d', 'high_intent', 'tenure_days']
CATEGORICAL = ['channel_name', 'device']


def standardized_difference(control, treatment):
    a, b = np.asarray(control, dtype=float), np.asarray(treatment, dtype=float)
    if min(len(a), len(b)) < 2 or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Balance requires at least two finite observations per arm")
    delta = b.mean() - a.mean()
    pooled = math.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return delta / pooled if pooled else (0.0 if delta == 0 else math.copysign(math.inf, delta))


def plan_grid(meta, daily_eligible=1000):
    if daily_eligible <= 0:
        raise ValueError("Daily eligible traffic must be positive")
    rows = []
    for e in meta.itertuples(index=False):
        for multiplier in (0.5, 1, 1.5):
            mde = e.planning_mde * multiplier
            for power in (.8, .9):
                baseline = e.planning_baseline
                if not 0 < baseline < baseline + mde < 1:
                    raise ValueError("Baseline and alternative must lie in (0, 1)")
                n = sample_per_arm(baseline, mde, power=power)
                enrollment = math.ceil(2 * n / daily_eligible)
                rows.append(dict(experiment=e.experiment_name, baseline_pct=100*baseline,
                                 mde_pp=100*mde, power=power, alpha=.0125,
                                 users_per_arm=n, total_users=2*n,
                                 daily_eligible_assumption=daily_eligible,
                                 enrollment_days=enrollment,
                                 complete_result_days=enrollment+int(e.window_days)-1))
    return pd.DataFrame(rows)


def audit(users, results, meta):
    if users.user_id.duplicated().any():
        raise ValueError("User grain violated")
    if not users.treatment.isin([0, 1]).all():
        raise ValueError("Invalid assignment")
    if not users.mature.isin([0, 1]).all():
        raise ValueError("Invalid maturity flag")
    rows, balance = [], []
    for e in meta.itertuples(index=False):
        d = users[users.experiment_id == e.experiment_id]
        a, b = d[d.treatment == 0], d[d.treatment == 1]
        if len(a) < 2 or len(b) < 2:
            raise ValueError(f"Missing arm for {e.experiment_name}")
        fields = [(col, a[col], b[col]) for col in BASELINE]
        for col in CATEGORICAL:
            if d[col].isna().any():
                raise ValueError(f"Missing category in {col}")
            fields.extend((f"{col}={value}", a[col].eq(value), b[col].eq(value))
                          for value in sorted(d[col].unique()))
        smds = []
        for feature, x, y in fields:
            val = standardized_difference(x, y)
            smds.append(abs(val))
            balance.append(dict(experiment=e.experiment_name, feature=feature,
                                control_mean=x.mean(), treatment_mean=y.mean(),
                                smd=val, flag_abs_ge_0_1=abs(val) >= .1))
        r = results.loc[results.experiment_id == e.experiment_id]
        if len(r) != 1:
            raise ValueError("Missing or duplicate experiment result")
        r = r.iloc[0]
        mature_a, mature_b = int(a.mature.sum()), int(b.mature.sum())
        if (mature_a, mature_b) != (r.n_control, r.n_treatment):
            raise ValueError("Results do not reconcile with mature assignments")
        p = srm(len(a), len(b), e.allocation_treatment)
        enough = min(mature_a, mature_b) >= r.planned_min_per_arm
        complete = mature_a+mature_b == len(d)
        flags = []
        if p < .001: flags.append("SRM")
        if not complete: flags.append("Incomplete window")
        if not enough: flags.append("Below planned sample")
        if max(smds) >= .1: flags.append("Covariate imbalance diagnostic")
        readiness = "Investigate before decision" if flags else "Design checks clear"
        rows.append(dict(experiment=e.experiment_name, all_assigned=len(d),
                         mature_control=mature_a, mature_treatment=mature_b,
                         planned_per_arm=int(r.planned_min_per_arm),
                         meets_planned_sample=enough, complete_window=complete,
                         all_assignment_srm_p=p, maximum_absolute_smd=max(smds),
                         readiness=readiness, flags="; ".join(flags),
                         original_decision=r.decision,
                         next_step=("Investigate diagnostics" if flags else
                                    "Independent validation; no automatic rollout" if r.decision == "Candidate for rollout"
                                    else "Hold or redesign; review guardrails")))
    return pd.DataFrame(rows), pd.DataFrame(balance)


def main():
    meta = pd.read_csv(ROOT/'data/raw/dim_experiment.csv')
    users = pd.read_csv(ROOT/'data/processed/unit_metrics.csv')
    results = pd.read_csv(ROOT/'reports/experiment_results.csv')
    checks, balance = audit(users, results, meta)
    checks.to_csv(ROOT/'reports/decision_readiness.csv', index=False)
    balance.to_csv(ROOT/'reports/baseline_balance.csv', index=False)
    plan_grid(meta).to_csv(ROOT/'reports/planning_sensitivity.csv', index=False)
    print(checks[['experiment', 'readiness', 'next_step']].to_string(index=False))


if __name__ == '__main__':
    main()
