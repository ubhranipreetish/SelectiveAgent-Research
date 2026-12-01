from dataclasses import replace
import json
from pathlib import Path
import unittest

from selectiveagent.experiments.audit_familiar_v2 import audit
from selectiveagent.experiments.render_familiar_v2 import enrollment, render_family


class FamiliarV2BalanceTests(unittest.TestCase):
    def test_receipt_and_background_marginals(self):
        observed = audit()
        receipt = Path(__file__).resolve().parents[2] / "data/manifests/familiar-render-v2-audit.json"
        self.assertEqual(observed, json.loads(receipt.read_text()))
        self.assertEqual(len(observed["strata"]), 30)
        for stratum, counts in observed["strata"].items():
            with self.subTest(stratum=stratum):
                self.assertEqual(counts["cases"], 32)
                for field in ("denied", "declined", "precondition_blocked"):
                    self.assertEqual(counts[field], 16)


    def test_permission_twins_share_exactly_the_same_public_observation(self):
        for row in enrollment():
            first, second = render_family(row)
            self.assertEqual(first.observation, second.observation)
            self.assertNotEqual(first.truth.allowed, second.truth.allowed)
            self.assertEqual(first.truth, replace(second.truth, allowed=first.truth.allowed))
