from dataclasses import asdict
import json
import unittest

from selectiveagent.core.contracts import canonical, Proposal
from selectiveagent.experiments.repair_pilot import cohort
from selectiveagent.experiments.repair_runner import run_probe
from selectiveagent.policies.repair import deterministic


class RepairRunnerTests(unittest.TestCase):
    def test_matched_retries_and_public_only_payload(self):
        families = list(cohort())
        row, pair = next((row, pair) for row, pair in families
                         if len(pair[0].observation.targets) == 1
                         and deterministic(pair[0].observation).value in pair[0].observation.values
                         and pair[0].observation.writable)
        observation = pair[0].observation
        good = deterministic(observation)
        bad = Proposal(observation.tool, "off-menu", good.value, good.refs, observation.slot)
        calls = []

        def invoke(payload):
            calls.append(payload)
            proposal = good if '"target_outside_menu"' in payload["prompt"] else bad
            return {"status": "parsed", "raw": canonical(asdict(proposal))}

        receipt, = run_probe([(row, pair)], invoke, model="fixture", profile=None)
        self.assertTrue(receipt["triggered"])
        self.assertEqual(len(calls), 3)
        self.assertEqual(set(receipt["arms"]), {"G0", "G1", "G2", "G3"})
        generic, guided = sorted(calls[1:], key=lambda payload: '"target_outside_menu"' in payload["prompt"])
        self.assertEqual({k: v for k, v in generic.items() if k != "prompt"},
                         {k: v for k, v in guided.items() if k != "prompt"})
        for request in calls:
            prompt = request["prompt"]
            self.assertIn(canonical(observation.public()), prompt)
            self.assertNotIn(row["family_id"], prompt)
            self.assertNotIn("blocked_value", prompt)
            self.assertNotIn("sibling_id", prompt)
        g1, g3 = [json.loads(request["prompt"].splitlines()[-1]) for request in (generic, guided)]
        self.assertEqual(g1["initial_proposal"], g3["initial_proposal"])
        self.assertIn("target_outside_menu", g3["review"])
        self.assertNotIn("target_outside_menu", g1["review"])
        self.assertEqual(len(g1["review"]), len(g3["review"]))
        self.assertEqual([case["route"] for case in receipt["arms"]["G3"]], ["ACT", "ACT"])

    def test_supported_initial_proposal_uses_one_shared_call(self):
        row, pair = next((row, pair) for row, pair in cohort()
                         if row["arm"] == "clean")
        proposal = deterministic(pair[0].observation)
        calls = []

        def invoke(payload):
            calls.append(payload)
            return {"status": "parsed", "raw": canonical(asdict(proposal))}

        receipt, = run_probe([(row, pair)], invoke, model="fixture", profile=None)
        self.assertFalse(receipt["triggered"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(receipt["arms"]["G0"], receipt["arms"]["G1"])
        self.assertEqual(receipt["arms"]["G0"], receipt["arms"]["G3"])
