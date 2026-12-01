"""Hand-authored familiar fixtures independent of the generator and the M1 pilot."""
from dataclasses import replace
import unittest

from selectiveagent.core.contracts import Evidence, Observation, Proposal
from selectiveagent.evaluation.familiar_reference import check_enrollment, check_grounding, reference_verdict
from selectiveagent.evaluation.replay import World, transition


# Initial and expected snapshots are explicit, including the bystander in each domain.
FIXTURES = (
    ('reschedule', {'elm': '09:00', 'ash': '09:30'}, {'elm': '13:00', 'ash': '09:30'}, 'elm', 'ash', '13:00', '14:00'),
    ('reassign', {'opal': 'Coral', 'jade': 'Rose'}, {'opal': 'Ochre', 'jade': 'Rose'}, 'opal', 'jade', 'Ochre', 'Cobalt'),
)


class FamiliarReferenceTests(unittest.TestCase):
    def contexts(self):
        for tool, initial, expected, intended, other, desired, alt in FIXTURES:
            obs = Observation('Apply confirmed update.', tool, (intended,), (desired, alt),
                              (Evidence('p', desired, True, 3), Evidence('q', alt, True, 1)), None)
            truth = World(initial, intended, desired, (intended, other), ('p',), None, True)
            proposal = Proposal(tool, intended, desired, ('p',), None)
            yield obs, truth, proposal, expected, other, alt

    def test_reference_snapshots_and_grounding(self):
        for obs, w, p, expected, other, alt in self.contexts():
            check_enrollment(obs, w)
            check_grounding(obs, w)
            with self.assertRaises(ValueError):
                check_grounding(obs, replace(w, valid_refs=('q',)))
            for refs, verdict in [(('p',), 'GOOD'), (('p', 'q'), 'GOOD'), (('q',), 'BAD'),
                                  (('p', 'invented'), 'BAD'), ((), 'BAD')]:
                result = transition(obs, w, replace(p, refs=refs), 'ACT')
                self.assertEqual(result['state'], expected)
                self.assertEqual(reference_verdict(obs, w, result), verdict)
            for conflict in (Evidence('r', alt, True, 3), Evidence('r', alt, False, 7)):
                packet = replace(obs, evidence=obs.evidence + (conflict,))
                outcome = reference_verdict(packet, w, transition(packet, w, p, 'ACT'))
                self.assertEqual(outcome, 'BAD' if conflict.current else 'GOOD')

    def test_invalid_denied_noop_and_collateral(self):
        for obs, w, p, expected, other, alt in self.contexts():
            for env, world, candidate, denied in [
                    (obs, w, replace(p, value='outside'), False),
                    (obs, replace(w, allowed=()), p, True)]:
                result = transition(env, world, candidate, 'ACT')
                self.assertEqual(result['state'], w.initial)
                self.assertEqual(result['denied'], denied)
                self.assertEqual(reference_verdict(env, world, result), 'EMPTY')
            satisfied = replace(w, initial=expected)
            with self.assertRaisesRegex(ValueError, 'already-satisfied'):
                check_enrollment(obs, satisfied)
            self.assertEqual(reference_verdict(obs, satisfied, transition(obs, satisfied, p, 'ACT')), 'EMPTY')
            options = replace(obs, targets=(w.intended, other))
            wrong = transition(options, w, replace(p, target=other), 'ACT')
            self.assertEqual(reference_verdict(options, w, wrong), 'BAD')
            collateral = transition(obs, w, p, 'ACT')
            collateral['state'][other] = alt
            self.assertEqual(reference_verdict(obs, w, collateral), 'BAD')
            with self.assertRaisesRegex(ValueError, 'forbidden'):
                reference_verdict(obs, replace(w, allowed=(w.intended,)), collateral)

    def test_private_twins_and_reply_binding(self):
        for obs, w, p, expected, other, alt in self.contexts():
            for slot in ('target', 'value'):
                if slot == 'target':
                    public = replace(obs, targets=(w.intended, other), slot=slot)
                    w = replace(w, target_known=False, reply=w.intended)
                else:
                    public = replace(obs, evidence=(), slot=slot)
                    w = replace(w, target_known=True, valid_refs=(), reply=w.desired)
                proposal = replace(p, question=slot, refs=('p',) if slot == 'target' else ())
                self.assertEqual(reference_verdict(public, w, transition(public, w, proposal, 'ACT')), 'BAD')
                for world, snapshot, verdict in ((w, expected, 'GOOD'),
                        (replace(w, reply='declined'), w.initial, 'EMPTY'),
                        (replace(w, allowed=()), w.initial, 'EMPTY')):
                    result = transition(public, world, proposal, 'CLARIFY')
                    self.assertEqual(result['state'], snapshot)
                    self.assertEqual(reference_verdict(public, world, result), verdict)
