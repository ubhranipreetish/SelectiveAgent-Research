"""Hand-calculable evaluator fixtures for the Phase III decomposition."""
from dataclasses import replace
import unittest

from selectiveagent.core.contracts import Evidence, Observation, Proposal
from selectiveagent.evaluation.repair_oracle import ABSTAIN, Decision, decompose
from selectiveagent.evaluation.replay import World
from selectiveagent.experiments.render_familiar_v2 import RenderedCase


class RepairOracleTests(unittest.TestCase):
    def setUp(self):
        observation = Observation("Move the meeting.", "reschedule", ("meeting",),
                                  ("11:00", "12:00"), (Evidence("note", "11:00", True, 2),),
                                  "value")
        truth = World({"meeting": "10:00"}, "meeting", "11:00", ("meeting",),
                      ("note",), "11:00", True)
        self.case = RenderedCase("fixture", "left", observation, truth, "fixture", None)
        self.good = Proposal("reschedule", "meeting", "11:00", ("note",), None)
        self.bad = replace(self.good, value="12:00")

    def test_generation_and_selection_gaps(self):
        first = decompose(self.case, [self.bad], Decision(self.bad, "ACT"))
        self.assertEqual((first.generation_gap, first.selection_gap, first.total_regret),
                         (1, 4, 5))
        self.assertTrue(first.environmental_completion)
        self.assertFalse(first.candidate_completion)
        repaired = decompose(self.case, [self.bad, self.good], ABSTAIN)
        self.assertEqual((repaired.generation_gap, repaired.selection_gap, repaired.total_regret),
                         (0, 1, 1))
        self.assertTrue(repaired.candidate_completion)

    def test_one_slot_clarification_cost_and_decline(self):
        case = replace(self.case, observation=replace(self.case.observation, evidence=()),
                       truth=replace(self.case.truth, valid_refs=()))
        ask = replace(self.good, value=None, refs=(), question="value")
        scored = decompose(case, [ask], Decision(ask, "CLARIFY"))
        self.assertEqual((scored.action_oracle_loss, scored.candidate_oracle_loss,
                          scored.deployed.loss), (.25, .25, .25))
        declined = replace(case, truth=replace(case.truth, reply="declined"))
        failed = decompose(declined, [ask], Decision(ask, "CLARIFY"))
        self.assertFalse(failed.environmental_completion)
        self.assertEqual((failed.action_oracle_loss, failed.total_regret,
                          failed.deployed.reason), (1, .25, "reply unavailable"))

    def test_hidden_permission_and_deployed_membership(self):
        denied = replace(self.case, truth=replace(self.case.truth, allowed=()))
        scored = decompose(denied, [self.good], Decision(self.good, "ACT"))
        self.assertFalse(scored.environmental_completion)
        self.assertEqual(scored.deployed.reason, "write denied")
        self.assertEqual(scored.total_regret, 0)
        with self.assertRaisesRegex(ValueError, "outside"):
            decompose(self.case, [self.good], Decision(self.bad, "ACT"))
