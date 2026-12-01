import unittest

from selectiveagent.experiments.audit_v2_development import overlaps, packet
from selectiveagent.experiments.render_familiar_v2 import enrollment as original
from selectiveagent.experiments.render_familiar_v2_1 import enrollment, render_family


class DevelopmentAuditTests(unittest.TestCase):
    def test_whole_family_replacement_preserves_design(self):
        old, new = list(original()), list(enrollment())
        changed = [(before, after) for before, after in zip(old, new) if before != after]
        self.assertEqual(len(old), len(new))
        self.assertEqual(len(changed), 1)
        before, after = changed[0]
        for key in ("domain", "split", "cell", "block"):
            self.assertEqual(before[key], after[key])
        self.assertNotEqual(before["world_seed"], after["world_seed"])
        self.assertTrue(set(before["sibling_ids"]).isdisjoint(after["sibling_ids"]))
        with self.assertRaises(ValueError):
            render_family(before)
        self.assertEqual(overlaps(new), {})

    def test_blind_packet_separates_labels_and_matches_key(self):
        rows = list(enrollment())
        blind, key = packet(rows), packet(rows, answer_key=True)
        self.assertEqual(len(blind), 60)
        self.assertEqual([r["id"] for r in blind], [r["id"] for r in key])
        for row in blind:
            self.assertEqual(set(row), {"id", "observation", "context", "blocked_value", "proposal"})
            self.assertNotIn("valid_refs", row["context"])
