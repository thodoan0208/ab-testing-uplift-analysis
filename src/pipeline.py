from pathlib import Path
import sqlite3
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
TABLES=['dim_date','dim_experiment','dim_channel','dim_user','fact_assignments','fact_events','fact_orders','fact_ads_daily']
VIEWS=['v_unit_metrics','v_experiment_arm','v_daily_arm']
REPORTS=['arm_scorecard','sql_observed_lift','campaign_moderator','background_media','daily_assignments','reconciliation']
def build():
    con=sqlite3.connect(':memory:'); con.executescript((ROOT/'sql/01_schema.sql').read_text())
    for t in TABLES:
        df=pd.read_csv(ROOT/f'data/raw/{t}.csv')
        con.executemany(f"INSERT INTO {t} VALUES ({','.join('?' for _ in df.columns)})",df.itertuples(index=False,name=None))
    con.executescript((ROOT/'sql/02_views.sql').read_text()); con.commit(); return con
def export(con):
    for v in VIEWS: pd.read_sql_query(f'SELECT * FROM {v}',con).to_csv(ROOT/f'data/processed/{v[2:]}.csv',index=False)
    queries=[q.strip() for q in (ROOT/'sql/03_analysis.sql').read_text().split(';') if q.strip()]; assert len(queries)==len(REPORTS)
    for n,q in zip(REPORTS,queries): pd.read_sql_query(q,con).to_csv(ROOT/f'reports/{n}.csv',index=False)
if __name__=='__main__':
    with build() as c: export(c)
