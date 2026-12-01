"""Portable evidence checks for the locked Phase III pilot."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "verify_phase_iii_pairs", ROOT / "analysis/scripts/verify_phase_iii_pairs.py")
PAIRS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PAIRS)


class PhaseIIIPairedEvidenceTests(unittest.TestCase):
    def test_paired_summary_reproduces_the_release(self):
        summary = PAIRS.summarize()
        expected = ROOT / "analysis/tables/phase-iii-paired-summary.json"
        self.assertEqual(json.dumps(summary, indent=2, sort_keys=True) + "\n", expected.read_text())
        PAIRS.verify_receipt(summary, json.loads(PAIRS.RECEIPT.read_text())["domains"])
        for result in summary.values():
            self.assertEqual(result["families"], 16)
            self.assertEqual(result["sibling_cases"], 32)
            self.assertEqual(result["environmental_supported_cases"], 22)
            self.assertEqual(result["route_disagreements"], 0)
            self.assertEqual(result["outcome_disagreements"], 0)
            self.assertEqual(result["guided_minus_generic_loss_counts"], {0.0: 32})

    def test_impossible_oracle_order_is_rejected(self):
        row = dict(route="ACT", outcome="GOOD", loss="0", candidate_oracle_loss="1",
                   menu_oracle_loss="0", retry="1", candidate_completion="0",
                   environmental_completion="1")
        with self.assertRaisesRegex(ValueError, "oracle sets do not nest"):
            PAIRS.validate_case(dict.fromkeys(PAIRS.ARMS, row))
