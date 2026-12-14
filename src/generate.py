"""Fictional randomized user-level experiments; fixed seed, USD cents, calendar UTC."""
from pathlib import Path
from datetime import date,timedelta
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
START=date(2026,10,1); END=date(2026,11,4)
EXPERIMENTS=[
 (1,'Campaign targeting','purchase',24000,.10,.02,0),
 (2,'Landing page','purchase',16000,.12,.02,0),
 (3,'Onboarding','activation',16000,.30,.03,0),
 (4,'Promotion','purchase',18000,.14,.02,0)]
CHANNELS=[(1,'Google Ads',1),(2,'Meta Ads',1),(3,'TikTok Ads',1),(4,'Email',0),(5,'Organic',0)]
def generate(seed=42):
    rng=np.random.default_rng(seed)
    dates=[START+timedelta(days=i) for i in range((END-START).days+1)]
    users=[]; assignments=[]; events=[]; orders=[]; ads=[]; uid=eid=oid=0
    # Background acquisition aggregate (not linked to individual experiment exposure or revenue).
    for d in dates[:28]:
        for cid,_,paid in CHANNELS:
            if paid:
                impressions=int(rng.integers(18000,42000)); clicks=int(rng.binomial(impressions,{1:.036,2:.025,3:.019}[cid]))
                ads.append((d.isoformat(),cid,impressions,clicks,int(clicks*{1:63,2:48,3:37}[cid])))
    for exp,name,primary,n,baseline,mde,_ in EXPERIMENTS:
        for _ in range(n):
            uid+=1
            channel=int(rng.choice([1,2,3,4,5],p=[.25,.23,.22,.12,.18]))
            device=str(rng.choice(['Android','iOS','Desktop'],p=[.50,.32,.18]))
            prior=int(rng.poisson(2.5)); prior_orders=int(rng.poisson(.65)); high_intent=int(rng.random()<.36)
            tenure=int(rng.integers(1,181))
            # All features measured before assignment; no outcome leakage.
            users.append((uid,channel,device,prior,prior_orders,high_intent,tenure))
            day=START+timedelta(days=int(rng.integers(0,28))); t=int(rng.random()<.5)
            exposed=int(rng.random()<(.94 if t else .97))
            contact=20 if exp==1 and t and exposed else 0
            assignments.append((uid,exp,day.isoformat(),t,exposed,contact))
            base=baseline+.025*(prior_orders>0)+.02*high_intent+.004*(prior-2)-.012*(channel==3)
            if exp==3: base+=.018*(device=='iOS')
            delta={1:.10*high_intent-.035*(1-high_intent)+.015*(prior_orders>0),2:.035,3:.008,4:.047}[exp]
            prob=np.clip(base+t*exposed*delta,.01,.95)
            converted=rng.random()<prob
            activation=converted if exp==3 else rng.random()<.25
            # activation primary for onboarding; purchase independent conditional on activation there.
            purchase=(rng.random() < (.25 if activation else .035)) if exp==3 else converted
            def event(kind,day):
                nonlocal eid
                eid+=1; events.append((eid,uid,day.isoformat(),kind))
            if exposed: event('experience_view',day)
            if activation: event('activation',day+timedelta(days=int(rng.integers(0,7))))
            if purchase:
                when=day+timedelta(days=int(rng.integers(0,7))); event('purchase',when)
                oid+=1
                gross=int(rng.integers(4000,14001)); discount=int(round(gross*(.35 if exp==4 and t and exposed else .05)))
                ret=rng.random()<(.08 if exp==4 and t and exposed else .045)
                refund=gross-discount if ret else 0
                cogs=0 if ret else int(round(gross*.50))
                orders.append((oid,uid,when.isoformat(),gross,discount,refund,cogs))
                if ret: event('refund',when)
    tables={
      'dim_date':([(d.isoformat(),d.strftime('%Y-%m')) for d in dates],['date_key','month']),
      'dim_experiment':([(i,n,k,b,m,0.5,7) for i,n,k,_,b,m,_ in EXPERIMENTS],['experiment_id','experiment_name','primary_event','planning_baseline','planning_mde','allocation_treatment','window_days']),
      'dim_channel':(CHANNELS,['channel_id','channel_name','is_paid']),
      'dim_user':(users,['user_id','channel_id','device','prior_sessions_30d','prior_orders_90d','high_intent','tenure_days']),
      'fact_assignments':(assignments,['user_id','experiment_id','assignment_date','treatment','exposed','contact_cost_cents']),
      'fact_events':(events,['event_id','user_id','event_date','event_name']),
      'fact_orders':(orders,['order_id','user_id','order_date','gross_cents','discount_cents','refund_cents','net_cogs_cents']),
      'fact_ads_daily':(ads,['date_key','channel_id','impressions','clicks','spend_cents'])}
    for t,(rows,cols) in tables.items(): pd.DataFrame(rows,columns=cols).to_csv(ROOT/f'data/raw/{t}.csv',index=False)
    return {t:len(rows) for t,(rows,_) in tables.items()}
if __name__=='__main__':print(generate())
