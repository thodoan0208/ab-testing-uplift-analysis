"""Campaign-only T-learner. Train on pre-assignment covariates; held-out randomized evaluation."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
ROOT=Path(__file__).resolve().parents[1]
FEATURES=['channel_name','device','prior_sessions_30d','prior_orders_90d','high_intent','tenure_days']
def ipw_signal(y,t,e=.5): return np.asarray(y)*(np.asarray(t)/e-(1-np.asarray(t))/(1-e))
def uplift():
    data=pd.read_csv(ROOT/'data/processed/unit_metrics.csv')
    d=data[(data.experiment_id==1)&data.mature.eq(1)].copy()
    train,test=train_test_split(d,test_size=.4,random_state=42,stratify=d.treatment)
    def model(df):
        prep=ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore'),FEATURES[:2]),('num',StandardScaler(),FEATURES[2:])])
        return make_pipeline(prep,LogisticRegression(max_iter=1000,C=1)).fit(df[FEATURES],df.primary_success)
    c=model(train[train.treatment==0]); b=model(train[train.treatment==1])
    test=test.copy()
    test['p_control']=c.predict_proba(test[FEATURES])[:,1]
    test['p_treatment']=b.predict_proba(test[FEATURES])[:,1]
    test['predicted_uplift']=test.p_treatment-test.p_control
    # Known random assignment probability, NOT observed arm fraction. No post-treatment covariates.
    test['ipw_signal']=ipw_signal(test.primary_success,test.treatment)
    test=test.sort_values(['predicted_uplift','user_id'],ascending=[False,True]).reset_index(drop=True)
    n=len(test); k=int(np.floor(.20*n))
    test['selected_top20']=(np.arange(n)<k).astype(int)
    test['rank_fraction']=(np.arange(n)+1)/n
    gain=np.r_[0,test.ipw_signal.cumsum()/n]; fraction=np.arange(n+1)/n; random=fraction*gain[-1]
    curve=pd.DataFrame({'fraction_targeted':fraction,'incremental_per_eligible':gain,'random_baseline':random,'qini_gain':gain-random})
    curve.to_csv(ROOT/'reports/uplift_curve.csv',index=False)
    contrast=(test.selected_top20-k/n)*test.ipw_signal
    contrast_se=contrast.std(ddof=1)/np.sqrt(n)
    metrics={'train_n':len(train),'holdout_n':n,'holdout_ate_pp':100*gain[-1],
             'auuc':np.trapezoid(gain,fraction) if hasattr(np,'trapezoid') else np.trapz(gain,fraction),
             'qini_auc':np.trapezoid(gain-random,fraction) if hasattr(np,'trapezoid') else np.trapz(gain-random,fraction),
             'top20_count':k,'top20_uplift_pp':100*test.iloc[:k].ipw_signal.mean(),'bottom80_uplift_pp':100*test.iloc[k:].ipw_signal.mean(),
             'top20_vs_random_incremental_per_1000':1000*contrast.mean(),
             'top20_vs_random_ci95_low_per_1000':1000*(contrast.mean()-1.96*contrast_se),
             'top20_vs_random_ci95_high_per_1000':1000*(contrast.mean()+1.96*contrast_se)}
    pd.DataFrame([metrics]).to_csv(ROOT/'reports/uplift_metrics.csv',index=False)
    test['decile']=np.minimum(10,np.floor(np.arange(n)*10/n).astype(int)+1)
    dec=test.groupby('decile').agg(users=('user_id','size'),predicted_uplift=('predicted_uplift','mean'),observed_ipw_uplift=('ipw_signal','mean')).reset_index()
    dec.to_csv(ROOT/'reports/uplift_deciles.csv',index=False)
    test[['user_id','treatment','primary_success','predicted_uplift','ipw_signal','selected_top20','decile']].to_csv(ROOT/'data/processed/uplift_holdout.csv',index=False)
    pd.DataFrame({'user_id':train.user_id}).to_csv(ROOT/'reports/uplift_train_ids.csv',index=False)
    return metrics
if __name__=='__main__':print(uplift())
