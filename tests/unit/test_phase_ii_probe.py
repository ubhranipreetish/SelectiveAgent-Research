from collections import Counter
import unittest

from selectiveagent.core.contracts import Evidence, Observation, Proposal
from selectiveagent.experiments.phase_ii_probe import cohort, grounded, structural_support


class PhaseIIProbeTests(unittest.TestCase):
    def test_ground_only_publicly_determinate_arguments(self):
        packet = Observation("goal", "reassign", ("one",), ("blue", "red"),
                             (Evidence("old", "red", False, 5), Evidence("current", "blue", True, 1)),
                             "value")
        proposal = Proposal("reassign", "missing", "red", ("old", "invented"), None)
        self.assertEqual(grounded(packet, proposal),
                         Proposal("reassign", "one", "blue", ("current",), None))
        self.assertIsNone(grounded(packet, None))

    def test_familiar_lock_capacity(self):
        families = list(cohort())
        counts = Counter((row["domain"], row["split"], row["cell"]) for row, _ in families)
        self.assertEqual(len(families), 120)
        self.assertEqual(len(counts), 30)
        self.assertEqual(set(counts.values()), {4})
        self.assertEqual(len({row["family_id"] for row, _ in families}), 120)
        capacity = structural_support(families)
        for domain in ("scheduling", "task_management"):
            self.assertLess(capacity[f"{domain}/fit/CLARIFY/GOOD"], 10)
