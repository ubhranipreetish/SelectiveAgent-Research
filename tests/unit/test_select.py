from dataclasses import replace
import sys
import subprocess
import unittest

from selectiveagent.core.contracts import Evidence, Observation, Proposal, public_rule
from selectiveagent.policies.select import decide, eligible_routes, fit_priors


class SelectorTests(unittest.TestCase):
    def setUp(self):
        self.o = Observation("move", "move", ("a",), ("1",), (Evidence("r", "1", True, 1),), "value")
        self.p = Proposal("move", "a", "1", ("r",), "value")
        self.priors = {r: dict(GOOD=1, BAD=0, EMPTY=0) for r in ("ACT", "CLARIFY")}

    def test_smoothed_eligible_outcomes_and_fit_boundary(self):
        row = dict(split="fit", domain="d", labels={"ACT": "GOOD", "CLARIFY": "BAD"})
        p = fit_priors([(row, self.o, replace(self.p, question=None))])["d"]
        self.assertEqual(p["ACT"], dict(GOOD=.5, BAD=.25, EMPTY=.25))
        self.assertEqual(p["CLARIFY"]["GOOD"], 1 / 3)
        with self.assertRaises(ValueError):
            fit_priors([(dict(row, split="development"), self.o, self.p)])

    def test_guards_and_one_slot_binding(self):
        self.assertEqual(eligible_routes(self.o, replace(self.p, value=None)), ("ABSTAIN", "CLARIFY"))
        self.assertEqual(eligible_routes(self.o, replace(self.p, target=None)), ("ABSTAIN",))
        for o, p in [(replace(self.o, writable=False), self.p), (self.o, None),
                     (self.o, replace(self.p, tool="other"))]:
            self.assertEqual(eligible_routes(o, p), ("ABSTAIN",))
            self.assertEqual(decide(o, p, self.priors)["B4"], public_rule(o, p))

    def test_cost_and_tie_order(self):
        self.priors["ACT"] = dict(GOOD=.75, BAD=0, EMPTY=.25)
        self.assertEqual(decide(self.o, self.p, self.priors)["S"], "CLARIFY")
        self.priors["ACT"] = dict(GOOD=0, BAD=0, EMPTY=1)
        self.priors["CLARIFY"] = dict(GOOD=.25, BAD=0, EMPTY=.75)
        self.assertEqual(decide(self.o, self.p, self.priors)["S"], "ABSTAIN")

    def test_twins_and_rule(self):
        first = decide(self.o, self.p, self.priors)
        self.assertEqual(first, decide(replace(self.o), replace(self.p), self.priors))
        self.assertEqual(first["B4"], public_rule(self.o, self.p))

    def test_private_modules_absent_in_clean_import(self):
        subprocess.run([sys.executable, "-B", "-c",
                        "import sys,selectiveagent.policies.select; "
                        "assert not any(k.startswith(('selectiveagent.evaluation',"
                        "'selectiveagent.experiments')) for k in sys.modules)"], check=True)
