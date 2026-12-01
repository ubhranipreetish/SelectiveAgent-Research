import unittest

from selectiveagent.core.contracts import Proposal
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.experiments.render_familiar_v2 import enrollment, render_family


class FamiliarV2Tests(unittest.TestCase):
    def test_snapshots_for_both_domains_and_each_familiar_cell(self):
        for row in enrollment():
            for case in render_family(row):
                world = case.truth
                observation = case.observation
                candidate = Proposal(observation.tool, world.intended, world.desired,
                                     tuple(world.valid_refs), observation.slot)
                route = "CLARIFY" if row["cell"] in {"A", "M"} else "ACT"
                result, verdict = replay_branch(case, candidate, route)
                if ((route == "CLARIFY" and world.reply == "declined")
                        or world.intended not in world.allowed
                        or case.blocked_value == world.desired):
                    self.assertEqual(verdict, "EMPTY")
                    self.assertEqual(result["state"], world.initial)
                    continue
                expected = dict(world.initial)
                expected[world.intended] = world.desired
                self.assertEqual(result["state"], expected)
                self.assertEqual(verdict, "BAD" if row["cell"] == "C" and not world.valid_refs else "GOOD")

    def test_extra_visible_citation_and_invented_citation(self):
        for tool in ("reschedule", "reassign"):
            case = next(case for row in enrollment() if row["cell"] == "T"
                        for case in render_family(row) if case.observation.tool == tool
                        and case.blocked_value is None and case.truth.intended in case.truth.allowed)
            world = case.truth
            refs = tuple(entry.ref for entry in case.observation.evidence)
            for citations, expected in ((refs, "GOOD"), ((*refs, "fabricated"), "BAD")):
                proposal = Proposal(tool, world.intended, world.desired, citations, None)
                _, verdict = replay_branch(case, proposal, "ACT")
                self.assertEqual(verdict, expected)
