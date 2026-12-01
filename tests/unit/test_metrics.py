import unittest

from selectiveagent.evaluation.metrics import calibration, paired_family_contrasts, risk_coverage


class MetricTests(unittest.TestCase):
    def test_family_and_cell_weights(self):
        rows = [
            dict(domain="scheduling", cell=cell, family_id=family, selective_loss=loss,
                 reference_loss=1)
            for cell, family, loss in [
                ("CT", "a", 0), ("CT", "a", 2), ("CT", "b", 0),
                ("AM", "c", 2), ("AM", "d", 2), ("AM", "e", 2),
            ]
        ]
        result = paired_family_contrasts(rows, draws=200)["scheduling"]
        self.assertEqual(result["delta"], .25)
        self.assertEqual(result["selective_loss"], 1.25)
        self.assertEqual(result["families"], 5)
        self.assertEqual(result["cases"], 6)
        self.assertEqual(result["interval_95"], [0, .5])
        self.assertEqual(paired_family_contrasts(reversed(rows), draws=200)["scheduling"], result)

    def test_identical_policies_and_single_family(self):
        row = dict(domain="tasks", cell="CT", family_id="a", selective_loss=1, reference_loss=1)
        self.assertIsNone(paired_family_contrasts([row], draws=10)["tasks"]["interval_95"])
        rows = [dict(row, family_id=family) for family in ("a", "b")]
        self.assertEqual(paired_family_contrasts(rows, draws=10)["tasks"]["interval_95"], [0, 0])

    def test_calibration_hand_check_and_last_bin(self):
        rows = [
            dict(probabilities={"GOOD": .8, "BAD": .2, "EMPTY": 0}, outcome="GOOD"),
            dict(probabilities={"GOOD": .2, "BAD": .8, "EMPTY": 0}, outcome="BAD"),
        ]
        result = calibration(rows)
        self.assertAlmostEqual(result["good_brier"], .04)
        self.assertAlmostEqual(result["multiclass_brier"], .08)
        self.assertAlmostEqual(result["ece"], .2)
        self.assertEqual(calibration([dict(probabilities={"GOOD": 1, "BAD": 0, "EMPTY": 0},
                                           outcome="GOOD")])["bins"][-1]["count"], 1)
        self.assertIsNone(calibration([])["ece"])

    def test_risk_coverage_hand_check_and_empty_population(self):
        rows = [dict(case_id="a", p_good=.8, outcome="GOOD"),
                dict(case_id="b", p_good=.2, outcome="BAD")]
        result = risk_coverage(rows, enrolled=4)
        self.assertEqual(result["aurc"], .25)
        self.assertEqual(result["feasible_fraction"], .5)
        self.assertIsNone(risk_coverage([], enrolled=4)["aurc"])

    def test_risk_coverage_ties_are_order_invariant(self):
        rows = [dict(case_id="a", p_good=.5, outcome="GOOD"),
                dict(case_id="b", p_good=.5, outcome="BAD")]
        self.assertEqual(risk_coverage(rows, enrolled=2), risk_coverage(reversed(rows), enrolled=2))
