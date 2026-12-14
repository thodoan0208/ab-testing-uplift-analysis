"""Fixed-horizon ITT inference; binary primary with Holm family-wise adjustment."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm,chi2,t
ROOT=Path(__file__).resolve().parents[1]
def binary_diff(c,nc,b,nb):
    pc=c/nc; pb=b/nb; d=pb-pc; pooled=(b+c)/(nb+nc)
    se0=np.sqrt(pooled*(1-pooled)*(1/nc+1/nb))
    p=float(2*norm.sf(abs(d/se0))) if se0 else 1.0
    se=np.sqrt(pc*(1-pc)/nc+pb*(1-pb)/nb)
    return d,p,d-1.96*se,d+1.96*se
def holm(pvals):
    p=np.asarray(pvals,float); order=np.argsort(p); result=np.empty(len(p)); adj=np.maximum.accumulate((len(p)-np.arange(len(p)))*p[order]); result[order]=np.minimum(1,adj);return result
def srm(n0,n1,q=.5):
    n=n0+n1; expected=np.array([n*(1-q),n*q]); return float(chi2.sf(np.sum((np.array([n0,n1])-expected)**2/expected),1))
def welch_diff(a,b):
    # difference treatment minus control; USD per randomized user
    a=np.asarray(a,float); b=np.asarray(b,float); v0=a.var(ddof=1)/len(a);v1=b.var(ddof=1)/len(b)
    se=np.sqrt(v0+v1); d=b.mean()-a.mean()
    if not se:return d,d,d
    df=(v0+v1)**2/(v0*v0/(len(a)-1)+v1*v1/(len(b)-1))
    q=t.ppf(.975,df); return d,d-q*se,d+q*se
def sample_per_arm(p0,mde,alpha=.0125,power=.80):
    p1=p0+mde; avg=(p0+p1)/2
    return int(np.ceil((norm.ppf(1-alpha/2)*np.sqrt(2*avg*(1-avg))+norm.ppf(power)*np.sqrt(p0*(1-p0)+p1*(1-p1)))**2/mde**2))
def analyze():
    u=pd.read_csv(ROOT/'data/processed/unit_metrics.csv'); meta=pd.read_csv(ROOT/'data/raw/dim_experiment.csv')
    rows=[]
    for e in meta.itertuples(index=False):
        d=u[(u.experiment_id==e.experiment_id)&u.mature.eq(1)]
        a=d[d.treatment==0]; b=d[d.treatment==1]; n0=len(a);n1=len(b)
        diff,p,lo,hi=binary_diff(a.primary_success.sum(),n0,b.primary_success.sum(),n1)
        refund,_,rl,rh=binary_diff(a.refunded.sum(),n0,b.refunded.sum(),n1)
        prof,gl,gh=welch_diff(a.contribution_cents/100,b.contribution_cents/100)
        rec=dict(experiment_id=e.experiment_id,experiment_name=e.experiment_name,primary_event=e.primary_event,n_control=n0,n_treatment=n1,
                 control_rate=a.primary_success.mean(),treatment_rate=b.primary_success.mean(),difference_pp=100*diff,
                 relative_lift_pct=100*diff/a.primary_success.mean(),ci95_low_pp=100*lo,ci95_high_pp=100*hi,p_value=p,
                 srm_p=srm(n0,n1,e.allocation_treatment),control_exposure_rate=a.exposed.mean(),treatment_exposure_rate=b.exposed.mean(),
                 contribution_delta_usd=prof,contribution_ci95_low_usd=gl,contribution_ci95_high_usd=gh,
                 refund_delta_pp=100*refund,refund_ci95_low_pp=100*rl,refund_ci95_high_pp=100*rh,
                 planned_min_per_arm=sample_per_arm(e.planning_baseline,e.planning_mde),planning_baseline=e.planning_baseline,planning_mde=e.planning_mde)
        rows.append(rec)
    r=pd.DataFrame(rows);r['holm_p']=holm(r.p_value)
    def decision(x):
        if x.srm_p<.001:return 'Investigate SRM'
        if x.holm_p>=.05:return 'Inconclusive'
        if x.difference_pp<=0:return 'Do not ship: primary harm'
        if x.contribution_ci95_low_usd<-.25 or x.refund_ci95_high_pp>.5:return 'Hold: guardrail risk'
        return 'Candidate for rollout'
    r['decision']=r.apply(decision,axis=1)
    r.to_csv(ROOT/'reports/experiment_results.csv',index=False)
    return r
if __name__=='__main__': print(analyze()[['experiment_name','difference_pp','holm_p','srm_p','contribution_delta_usd','decision']].to_string(index=False))
