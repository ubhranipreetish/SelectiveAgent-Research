"""Stage B allocation invariants; rendered-world leakage needs a separate audit."""
from collections import Counter
import json
from pathlib import Path
import unittest

from selectiveagent.experiments.generate import enroll


class FamiliarEnrollmentTests(unittest.TestCase):
    def test_committed_manifest_matches_generator(self):
        root = Path(__file__).resolve().parents[2]
        manifest = root / "data/manifests/splits.json"
        self.assertEqual(manifest.read_text(), json.dumps(enroll(), indent=2) + "\n")

    def test_reproducible_disjoint_enrollment(self):
        manifest = enroll()
        self.assertEqual(manifest, enroll())
        rows = manifest["families"]
        self.assertEqual(len(rows), 48)
        for field in ("world_seed", "family_id"):
            self.assertEqual(len({row[field] for row in rows}), 48)
        self.assertTrue(all(len(row["sibling_ids"]) == 2 for row in rows))
        siblings = [case for row in rows for case in row["sibling_ids"]]
        self.assertEqual(len(set(siblings)), 96)

    def test_only_balanced_familiar_development_partitions(self):
        rows = enroll()["families"]
        for domain in ("scheduling", "task_management"):
            for split, expected in (("fit", 12), ("calibration", 6), ("development", 6)):
                cells = Counter(row["cell"] for row in rows
                                if row["domain"] == domain and row["split"] == split)
                self.assertEqual(sum(cells.values()), expected)
                self.assertEqual(set(cells), {"clean", "C", "T", "A", "M"})
                self.assertLessEqual(max(cells.values()) - min(cells.values()), 1)
