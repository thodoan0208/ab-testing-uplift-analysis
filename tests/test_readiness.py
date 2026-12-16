import unittest
import pandas as pd
from src.readiness import ROOT, audit, plan_grid, standardized_difference


class Readiness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meta = pd.read_csv(ROOT/'data/raw/dim_experiment.csv')
        cls.users = pd.read_csv(ROOT/'data/processed/unit_metrics.csv')
        cls.results = pd.read_csv(ROOT/'reports/experiment_results.csv')

    def test_smd(self):
        self.assertEqual(standardized_difference([0, 1], [0, 1]), 0)
        self.assertGreater(standardized_difference([0, 1], [1, 2]), 0)
        self.assertEqual(standardized_difference([1, 1], [1, 1]), 0)
        self.assertEqual(standardized_difference([0, 0], [1, 1]), float('inf'))
        with self.assertRaises(ValueError):
            standardized_difference([1, float('nan')], [1, 2])

    def test_planning_grid(self):
        grid = plan_grid(self.meta)
        self.assertEqual(len(grid), 24)
        for _, g in grid.groupby(['experiment', 'power']):
            self.assertTrue(g.sort_values('mde_pp').users_per_arm.is_monotonic_decreasing)
        for _, g in grid.groupby(['experiment', 'mde_pp']):
            self.assertTrue(g.sort_values('power').users_per_arm.is_monotonic_increasing)
        self.assertTrue((grid.complete_result_days == grid.enrollment_days + 6).all())
        with self.assertRaises(ValueError):
            plan_grid(self.meta, 0)

    def test_readiness_reconciles(self):
        checks, balance = audit(self.users, self.results, self.meta)
        self.assertEqual(checks.all_assigned.sum(), 74000)
        self.assertTrue(checks.meets_planned_sample.all())
        self.assertTrue(checks.complete_window.all())
        self.assertTrue((checks.all_assignment_srm_p >= .001).all())
        self.assertEqual(len(balance), 48)
        self.assertFalse(balance.flag_abs_ge_0_1.any())

    def test_bad_grain(self):
        bad = pd.concat([self.users, self.users.iloc[:1]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, 'grain'):
            audit(bad, self.results, self.meta)

    def test_incomplete_sample(self):
        users = self.users.copy()
        target = (users.experiment_id == 1) & (users.treatment == 0)
        users.loc[target, 'mature'] = 0
        results = self.results.copy()
        results.loc[results.experiment_id == 1, 'n_control'] = 0
        checks, _ = audit(users, results, self.meta)
        first = checks.iloc[0]
        self.assertFalse(first.complete_window)
        self.assertFalse(first.meets_planned_sample)
        self.assertIn('Incomplete window', first['flags'])
        self.assertIn('Below planned sample', first['flags'])


if __name__ == '__main__':
    unittest.main()
