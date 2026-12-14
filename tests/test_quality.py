import unittest,sqlite3
import numpy as np
import pandas as pd
from src.pipeline import ROOT,build,export
from src.experiment import binary_diff,holm,srm,sample_per_arm
from src.uplift import FEATURES,ipw_signal
class Warehouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=build()
    @classmethod
    def tearDownClass(cls):cls.c.close()
    def q(self,s):return self.c.execute(s).fetchone()[0]
    def test_fk(self):self.assertEqual(self.c.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_unique_assignments(self):self.assertEqual(self.q('SELECT COUNT(*) FROM fact_assignments'),self.q('SELECT COUNT(DISTINCT user_id) FROM fact_assignments'))
    def test_unit_coverage(self):self.assertEqual(self.q('SELECT COUNT(*) FROM fact_assignments'),self.q('SELECT COUNT(*) FROM v_unit_metrics'))
    def test_maturity(self):self.assertEqual(self.q('SELECT COUNT(*) FROM v_unit_metrics WHERE mature!=1'),0)
    def test_event_window(self):self.assertEqual(self.q("SELECT COUNT(*) FROM fact_events e JOIN fact_assignments a USING(user_id) WHERE julianday(e.event_date)-julianday(a.assignment_date) NOT BETWEEN 0 AND 6"),0)
    def test_order_window(self):self.assertEqual(self.q("SELECT COUNT(*) FROM fact_orders o JOIN fact_assignments a USING(user_id) WHERE julianday(o.order_date)-julianday(a.assignment_date) NOT BETWEEN 0 AND 6"),0)
    def test_purchase_event(self):self.assertEqual(self.q('SELECT SUM(purchase) FROM v_unit_metrics'),self.q('SELECT COUNT(*) FROM fact_orders'))
    def test_primary_event(self):self.assertEqual(self.q("SELECT COUNT(*) FROM v_unit_metrics WHERE (primary_event='purchase' AND primary_success!=purchase) OR (primary_event='activation' AND primary_success!=activation)"),0)
    def test_exposure(self):self.assertEqual(self.q("SELECT SUM(exposed) FROM fact_assignments"),self.q("SELECT COUNT(*) FROM fact_events WHERE event_name='experience_view'"))
    def test_contact_cost(self):self.assertEqual(self.q("SELECT COUNT(*) FROM fact_assignments WHERE contact_cost_cents!=CASE WHEN experiment_id=1 AND treatment=1 AND exposed=1 THEN 20 ELSE 0 END"),0)
    def test_revenue(self):self.assertEqual(self.q('SELECT SUM(net_cents) FROM v_unit_metrics'),self.q('SELECT SUM(gross_cents-discount_cents-refund_cents) FROM fact_orders'))
    def test_profit(self):self.assertEqual(self.q('SELECT SUM(contribution_cents) FROM v_unit_metrics'),self.q('SELECT SUM(gross_cents-discount_cents-refund_cents-net_cogs_cents) FROM fact_orders')-self.q('SELECT SUM(contact_cost_cents) FROM fact_assignments'))
    def test_refunds(self):self.assertEqual(self.q('SELECT SUM(refunded) FROM v_unit_metrics'),self.q('SELECT COUNT(*) FROM fact_orders WHERE refund_cents>0'))
    def test_arms(self):self.assertEqual(self.q('SELECT COUNT(*) FROM v_experiment_arm'),8)
    def test_arm_total(self):self.assertEqual(self.q('SELECT SUM(assigned) FROM v_experiment_arm'),self.q('SELECT COUNT(*) FROM fact_assignments'))
    def test_ad_spine(self):self.assertEqual(self.q('SELECT COUNT(*) FROM fact_ads_daily'),28*3)
    def test_duplicate_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):self.c.execute('INSERT INTO fact_assignments SELECT * FROM fact_assignments LIMIT 1')
        self.c.rollback()
    def test_sql_reports(self):export(self.c)
class Statistics(unittest.TestCase):
    def test_binary_zero(self):
        d,p,l,h=binary_diff(10,100,10,100);self.assertEqual(d,0);self.assertEqual(p,1);self.assertLess(l,0);self.assertGreater(h,0)
    def test_binary_signal(self):
        d,p,l,h=binary_diff(100,1000,150,1000);self.assertAlmostEqual(d,.05);self.assertLess(p,.001);self.assertLess(l,d);self.assertGreater(h,d)
    def test_holm(self):np.testing.assert_allclose(holm([.01,.04,.03,.002]),[.03,.06,.06,.008])
    def test_srm(self):self.assertEqual(srm(100,100),1); self.assertLess(srm(125,75),.001)
    def test_power(self):self.assertGreater(sample_per_arm(.1,.01),sample_per_arm(.1,.02))
    def test_ipw(self):np.testing.assert_allclose(ipw_signal([1,1,0,0],[1,0,1,0]),[2,-2,0,0])
    def test_no_feature_leakage(self):self.assertEqual(set(FEATURES),{'channel_name','device','prior_sessions_30d','prior_orders_90d','high_intent','tenure_days'})
    def test_holdout_disjoint(self):
        train=pd.read_csv(ROOT/'reports/uplift_train_ids.csv'); test=pd.read_csv(ROOT/'data/processed/uplift_holdout.csv');self.assertFalse(set(train.user_id)&set(test.user_id));self.assertEqual(len(train)+len(test),24000);self.assertEqual(int(test.selected_top20.sum()),1920)
    def test_curve_endpoints(self):
        curve=pd.read_csv(ROOT/'reports/uplift_curve.csv');self.assertAlmostEqual(curve.iloc[0].incremental_per_eligible,0);self.assertAlmostEqual(curve.iloc[-1].qini_gain,0);self.assertAlmostEqual(curve.iloc[-1].fraction_targeted,1)
    def test_sql_python(self):
        x=pd.read_csv(ROOT/'reports/sql_observed_lift.csv'); y=pd.read_csv(ROOT/'reports/experiment_results.csv');z=x.merge(y,on='experiment_name')
        np.testing.assert_allclose(z.absolute_lift_pp,z.difference_pp,atol=.00051)
if __name__=='__main__':unittest.main()
