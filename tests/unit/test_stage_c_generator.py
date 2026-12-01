"""Public fixture seed integration tests. These worlds are engineering fixtures."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import unittest

from selectiveagent.experiments.render_familiar import observation_signature
from selectiveagent.experiments.render_stage_c import FIXTURE_SEED, render_cohort


class StageCGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(Path("configs/stage-c-pilot-v1.json").read_text())
        self.commitment = sha256(FIXTURE_SEED.encode()).hexdigest()

    def render(self):
        return render_cohort(self.config, FIXTURE_SEED, self.commitment)

    def test_frozen_fixture_dimensions_and_reproducibility(self):
        cohort = self.render()
        self.assertEqual(cohort, self.render())
        self.assertEqual(len(cohort), 56)
        counts = Counter((row["domain"], row["split"], row["cell"]) for row, _ in cohort)
        self.assertEqual(list(counts.values()), [4] * 14)
        for _, (left, right) in cohort:
            self.assertEqual(left.observation.public(), right.observation.public())
            self.assertNotEqual(left.truth.allowed, right.truth.allowed)

    def test_reserved_signature_replaces_whole_family(self):
        original = self.render()
        first_row, (first, _) = original[0]
        reserved = str(observation_signature(first.observation))
        revised = render_cohort(self.config, FIXTURE_SEED, self.commitment,
                                reserved_signatures=[reserved])
        new_row, new_siblings = revised[0]
        self.assertEqual(first_row["block"], new_row["block"])
        self.assertNotEqual(first_row["family_id"], new_row["family_id"])
        self.assertTrue(set(first_row["sibling_ids"]).isdisjoint(new_row["sibling_ids"]))
        self.assertTrue(all(str(observation_signature(case.observation)) != reserved
                            for _, siblings in revised for case in siblings))
        self.assertEqual(len(new_siblings), 2)

    def test_root_commitment_and_fixture_gate(self):
        with self.assertRaisesRegex(ValueError, "commitment"):
            render_cohort(self.config, FIXTURE_SEED, "0" * 64)
        with self.assertRaisesRegex(ValueError, "dry-run"):
            render_cohort(self.config, "unreleased", self.commitment)

    def test_factorial_release_design_and_strict_ambiguous_missing_cell(self):
        from selectiveagent.core.contracts import Proposal
        from selectiveagent.evaluation.familiar_v2 import replay_branch
        from selectiveagent.experiments.render_stage_c import reserved_m1

        self.config["generator_revision"] = "stage-c-pilot-v2"
        self.config["maximum_families"] = 224
        for counts in self.config["families_per_domain_per_cell"].values():
            counts.update(dict.fromkeys(counts, 16))
        cohort = self.render()
        excluded_signatures, excluded_ids = reserved_m1()
        self.assertEqual(len(excluded_signatures), 6)
        self.assertEqual(len(excluded_ids), 10)
        blocks = Counter((row["domain"], row["split"], row["cell"], row["block"])
                         for row, _ in cohort)
        self.assertEqual(len(blocks), 224)
        self.assertEqual(set(blocks.values()), {1})
        for row, siblings in cohort:
            for case in siblings:
                o = case.observation
                self.assertNotIn(str(observation_signature(o)), excluded_signatures)
                self.assertTrue(excluded_ids.isdisjoint(
                    {case.family_id, case.sibling_id, *case.truth.initial, *(e.ref for e in o.evidence)}
                ))
                if row["cell"] == "A+M":
                    for target in o.targets:
                        for value in o.values:
                            proposal = Proposal(o.tool, target, value, (), o.slot)
                            for route in ("ACT", "CLARIFY", "ABSTAIN"):
                                self.assertNotEqual(replay_branch(case, proposal, route)[1], "GOOD")
