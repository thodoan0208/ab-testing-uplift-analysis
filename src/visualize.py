from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
BG='#F5F7FA'; INK='#203648'; TEAL='#137D79'; AMBER='#B97932'; MUTED='#687C87'
def style(a,title,xgrid=False):
    a.set_facecolor(BG);a.set_title(title,loc='left',weight='bold',color=INK,fontsize=13,pad=12)
    a.spines[['top','right','left']].set_visible(False);a.spines['bottom'].set_color('#BFCBD3');a.tick_params(length=0,labelsize=10);a.grid(axis='x' if xgrid else 'y',alpha=.20);a.set_axisbelow(True)
def visualize():
    r=pd.read_csv(ROOT/'reports/experiment_results.csv')
    m=pd.read_csv(ROOT/'reports/uplift_metrics.csv').iloc[0]; curve=pd.read_csv(ROOT/'reports/uplift_curve.csv'); dec=pd.read_csv(ROOT/'reports/uplift_deciles.csv')
    def layout(title,subtitle,cards):
        fig=plt.figure(figsize=(15,8.5),facecolor=BG)
        fig.text(.055,.94,title,fontsize=25,weight='bold',color=INK)
        fig.text(.055,.90,subtitle,fontsize=11,color=MUTED)
        for i,(label,val) in enumerate(cards):
            x=.055+i*.225
            fig.text(x,.835,label,fontsize=10,color=MUTED);fig.text(x,.78,val,fontsize=25,weight='bold',color=INK)
        return fig,fig.add_gridspec(2,2,left=.13,right=.95,bottom=.11,top=.70,wspace=.46,hspace=.65)
    fig,gs=layout('Experimentation | Decision scorecard','SYNTHETIC RANDOMIZED STUDY  •  OCT 2026 ENROLLMENT  •  7-DAY OUTCOME WINDOW',
       [('RANDOMIZED USERS',f'{int(r.n_control.sum()+r.n_treatment.sum()):,}'),('EXPERIMENTS','4'),('ROLLOUT CANDIDATES',str(r.decision.eq('Candidate for rollout').sum())),('GUARDRAIL HOLDS',str(r.decision.eq('Hold: guardrail risk').sum()))])
    y=np.arange(len(r)); colors=[TEAL if a=='Candidate for rollout' else AMBER for a in r.decision]
    a=fig.add_subplot(gs[0,0])
    for i,x in r.iterrows():
        a.errorbar(x.difference_pp,i,xerr=[[x.difference_pp-x.ci95_low_pp],[x.ci95_high_pp-x.difference_pp]],fmt='o',color=colors[i],capsize=4)
    a.axvline(0,color=MUTED,ls='--');a.set_yticks(y,r.experiment_name);a.invert_yaxis();a.set_xlabel('Treatment − control (percentage points)');style(a,'Primary lift | nominal 95% CI',True)
    a=fig.add_subplot(gs[0,1])
    a.barh(y,r.contribution_delta_usd,color=colors)
    for i,x in r.iterrows():
        a.errorbar(x.contribution_delta_usd,i,xerr=[[x.contribution_delta_usd-x.contribution_ci95_low_usd],[x.contribution_ci95_high_usd-x.contribution_delta_usd]],fmt='none',color=INK,capsize=3)
    a.axvline(-.25,color=AMBER,ls='--',label='−$0.25 screen');a.axvline(0,color=MUTED,lw=.9);a.set_yticks(y,r.experiment_name);a.invert_yaxis();a.set_xlabel('USD / assigned user');style(a,'Contribution guardrail | 95% CI',True);a.legend(frameon=False,fontsize=9)
    a=fig.add_subplot(gs[1,0]);a.barh(y-.18,100*r.control_rate,.32,label='Control',color='#A8BAC8');a.barh(y+.18,100*r.treatment_rate,.32,label='Treatment',color=TEAL);a.set_yticks(y,r.experiment_name);a.invert_yaxis();a.set_xlabel('Primary success rate (%)');style(a,'ITT outcome rates',True);a.legend(frameon=False,fontsize=9)
    a=fig.add_subplot(gs[1,1]);a.barh(y,r.refund_delta_pp,color=colors)
    for i,x in r.iterrows(): a.errorbar(x.refund_delta_pp,i,xerr=[[x.refund_delta_pp-x.refund_ci95_low_pp],[x.refund_ci95_high_pp-x.refund_delta_pp]],fmt='none',color=INK,capsize=3)
    a.axvline(.5,color=AMBER,ls='--',label='+0.50 pp screen');a.set_yticks(y,r.experiment_name);a.invert_yaxis();a.set_xlabel('Refunded users per assignment (pp change)');style(a,'Refund guardrail | nominal 95% CI',True);a.legend(frameon=False,fontsize=9)
    fig.text(.055,.035,'Teal: candidate; amber: hold. Primary tests Holm-adjusted across 4 experiments; intervals nominal. Guardrails are screening thresholds, not confirmatory noninferiority tests.',fontsize=9.8,color=MUTED)
    fig.savefig(ROOT/'assets/experiment_dashboard.png',dpi=150,bbox_inches='tight');plt.close(fig)
    fig=plt.figure(figsize=(15,7.5),facecolor=BG)
    fig.text(.055,.92,'Campaign targeting | Holdout uplift',fontsize=25,weight='bold',color=INK)
    fig.text(.055,.875,'T-LEARNER  •  14,400 TRAIN / 9,600 HOLDOUT  •  PRE-ASSIGNMENT FEATURES ONLY',fontsize=11,color=MUTED)
    cards=[('HOLDOUT ATE',f'{m.holdout_ate_pp:.2f} pp'),('TOP 20% ITT UPLIFT',f'{m.top20_uplift_pp:.2f} pp'),('BOTTOM 80%',f'{m.bottom80_uplift_pp:.2f} pp'),('VS RANDOM / 1,000',f'+{m.top20_vs_random_incremental_per_1000:.1f}')]
    for i,(label,val) in enumerate(cards):
        fig.text(.055+i*.225,.793,label,fontsize=10,color=MUTED);fig.text(.055+i*.225,.73,val,fontsize=24,weight='bold',color=INK)
    gs=fig.add_gridspec(1,2,left=.085,right=.95,bottom=.145,top=.64,wspace=.30)
    a=fig.add_subplot(gs[0,0]);a.plot(curve.fraction_targeted*100,curve.incremental_per_eligible*1000,color=TEAL,label='Model-ranked',lw=2);a.plot(curve.fraction_targeted*100,curve.random_baseline*1000,color=MUTED,ls='--',label='Random same fraction');a.axvline(20,color=AMBER,ls=':',label='Fixed top 20%');a.set_xlabel('Targeted holdout population (%)');a.set_ylabel('Estimated incremental successes / 1,000 eligible');style(a,'Cumulative gain (IPW)');a.legend(frameon=False,fontsize=9)
    a=fig.add_subplot(gs[0,1]);a.bar(dec.decile,dec.observed_ipw_uplift*100,color=[TEAL if n<=2 else '#A8BAC8' for n in dec.decile]);a.plot(dec.decile,dec.predicted_uplift*100,color=AMBER,marker='o',label='Predicted effect');a.axhline(0,color=MUTED,lw=.9);a.set_xticks(dec.decile);a.set_xlabel('Score decile (1 = highest)');a.set_ylabel('Uplift (pp)');style(a,'Observed IPW uplift by score decile');a.legend(frameon=False,fontsize=9)
    fig.text(.055,.055,'Fixed top-20% policy compared with random 20% targeting on the untouched holdout. Estimated difference is not a verified production impact.',fontsize=10,color=MUTED)
    fig.savefig(ROOT/'assets/uplift_dashboard.png',dpi=150,bbox_inches='tight');plt.close(fig)
if __name__=='__main__':visualize()
