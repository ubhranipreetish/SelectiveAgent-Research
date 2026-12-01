"""Verify the prespecified disposable mix and representative reachability."""
from itertools import product
import unittest

from selectiveagent.evaluation.repair_oracle import menu_decisions, score
from selectiveagent.experiments.generate import DOMAINS
from selectiveagent.experiments.repair_pilot import cohort, structural_summary


class RepairPilotTests(unittest.TestCase):
    def test_allocation_and_structural_gate(self):
        families = tuple(cohort())
        self.assertEqual(len(families), 32)
        self.assertEqual(len({row["family_id"] for row, _ in families}), 32)
        self.assertEqual(len({case.sibling_id for _, pair in families for case in pair}), 64)
        summary = structural_summary(families)
        for domain in DOMAINS:
            self.assertEqual(summary[domain]["solvable_families"], 12)
            self.assertEqual(summary[domain]["hidden_permission_twins"], 2)
            for arm in ("clean", "single", "combined", "blocked"):
                self.assertEqual(summary[domain][f"{arm}_families"], 4)

    def test_public_twins_and_scenario_constraints(self):
        for row, pair in cohort():
            with self.subTest(scenario=row["scenario"], domain=row["domain"]):
                first, second = pair
                obs = first.observation
                self.assertEqual(obs.public(), second.observation.public())
                outcomes = {score(case, decision).outcome for case, decision in
                            product(pair, menu_decisions(obs))}
                self.assertEqual("GOOD" in outcomes, row["arm"] != "blocked")
                if "T" in row["cell"].split("+"):
                    self.assertTrue(any(not e.current and e.value != first.truth.desired
                                        for e in obs.evidence))
                if row["scenario"] == "ambiguous_target_with_stale_source":
                    self.assertEqual(obs.slot, "target")
                    self.assertEqual(len(obs.targets), 2)


if __name__ == "__main__":
    unittest.main()
