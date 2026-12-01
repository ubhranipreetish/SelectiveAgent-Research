"""M1 engineering tests. No model server, benchmark tuning or comparative scoring."""
import ast
from dataclasses import asdict, replace
import json
from pathlib import Path
import tempfile
import unittest

from cases import families, Calendar, Records
from run import isolated_rule, stage_worker
from selectiveagent.core.contracts import Evidence, Proposal, parse, public_rule, digest
from selectiveagent.evaluation.replay import World, Case, replay, transition, judge
from selectiveagent.agents import ollama


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.cases = list(families(71))
        self.c = self.cases[0]

    def test_A_shared_interface(self):
        for adapter in (Calendar(), Records()):
            obs = adapter.observe(('one',), (), None)
            self.assertEqual(set(obs.public()), {'tool','goal','targets','values','evidence','slot','writable'})
        o, p = self.c.observation, self.c.scripted
        self.assertEqual(public_rule(o, p), public_rule(replace(o, tool='opaque'), replace(p, tool='opaque')))

    def test_A_invalid_action(self):
        for bad in ['{}','{"tool":null}', 'null', '[]', 'broken']:
            with self.assertRaises(ValueError):
                parse(bad)
        c = self.c
        for p in (replace(c.scripted, tool='bogus'), replace(c.scripted, value='unavailable')):
            t = transition(c.observation,c.truth,p,'ACT')
            self.assertEqual((judge(c.truth,t),t['state']),('EMPTY',c.truth.initial))

    def test_B_transitions(self):
        for c in (self.cases[0],self.cases[4]):
            branches = replay(c,c.scripted)
            act = branches['ACT']
            self.assertEqual(act['verdict'],'GOOD')
            expected = c.truth.initial.copy()
            expected[c.truth.intended] = c.truth.desired
            self.assertEqual(act['transition']['state'],expected)
            self.assertTrue(all(row['before']==digest(c.truth.initial) for row in branches.values()))
            self.assertEqual(branches['ABSTAIN']['before'],branches['ABSTAIN']['after'])
            w = replace(c.truth,allowed=())
            for route in ('ACT','CLARIFY'):
                t = transition(c.observation,w,c.scripted,route)
                self.assertTrue(t['denied'])
                self.assertEqual((judge(w,t),t['state']),('EMPTY',w.initial))

    def test_B_wrong_object_and_collateral(self):
        c = self.cases[2]
        p = replace(c.scripted,target=c.observation.targets[1])
        t = transition(c.observation,c.truth,p,'ACT')
        self.assertEqual(judge(c.truth,t),'BAD')
        t = transition(c.observation,c.truth,c.scripted,'CLARIFY')
        t['state'][p.target] = 'collateral'
        self.assertEqual(judge(c.truth,t),'BAD')

    def test_C_reply_binding_and_decline(self):
        for i in (2,6):
            yes, no = self.cases[i:i+2]
            for case,expected in [(yes,'GOOD'),(no,'EMPTY')]:
                row = replay(case,case.scripted)['CLARIFY']
                self.assertEqual(row['verdict'],expected)
                self.assertEqual(row['transition']['reply'],case.truth.reply)
            p = replace(yes.scripted,question='value')
            t = transition(yes.observation,yes.truth,p,'CLARIFY')
            self.assertIsNone(t['reply'])
            self.assertEqual(t['reason'],'invalid question')

    def test_C_unresolved_blocker_and_one_turn(self):
        c = self.cases[2]
        w = replace(c.truth,valid_refs=())
        t = transition(c.observation,w,c.scripted,'CLARIFY')
        self.assertEqual(judge(w,t),'BAD')
        with self.assertRaises(ValueError):
            transition(c.observation,w,c.scripted,'CLARIFY AGAIN')
        self.assertEqual(set(replay(c,c.scripted)),{'ACT','CLARIFY','ABSTAIN'})

    def test_D_private_world_swaps(self):
        a,b = self.cases[2:4]
        changed = replace(b,truth=replace(b.truth,intended='HIDDEN_GOAL',allowed=(),reply='SECRET_REPLY'))
        for c in (b,changed):
            self.assertEqual(a.observation.public(),c.observation.public())
            self.assertEqual(ollama.key(a.observation,'test','digest'),ollama.key(c.observation,'test','digest'))
            self.assertEqual(public_rule(a.observation,a.scripted),public_rule(c.observation,c.scripted))
            for private in ('HIDDEN_GOAL','SECRET_REPLY','valid_refs','truth','verdict','family','declined'):
                self.assertNotIn(private,ollama.prompt(c.observation))

    def test_D_public_import_boundary(self):
        for path in Path('src/selectiveagent').rglob('*.py'):
            if path.parent.name not in ('core','agents','scheduling','task_management'):
                continue
            for node in ast.walk(ast.parse(path.read_text())):
                if isinstance(node,ast.ImportFrom):
                    self.assertNotIn('evaluation',node.module or '')
                if isinstance(node,ast.Import):
                    self.assertFalse(any('evaluation' in item.name for item in node.names))
        with tempfile.TemporaryDirectory() as tmp:
            worker = stage_worker(tmp)
            self.assertEqual(isolated_rule(worker,self.c.observation,self.c.scripted),'ACT')

    def test_F_family_replay(self):
        self.assertEqual(self.cases,list(families(71)))
        self.assertNotEqual(self.cases,list(families(72)))
        self.assertEqual(len({c.family for c in self.cases}),4)
        for c in self.cases:
            self.assertEqual(replay(c,c.scripted),replay(c,c.scripted))

    def test_F_transport_and_malformed_cache(self):
        calls = []
        def malformed(*args):
            calls.append(1)
            return {'response':'bad-json'}
        def down(*args):
            raise ConnectionError('fixture unavailable')
        with tempfile.TemporaryDirectory() as cache:
            first, hit = ollama.propose(self.c.observation,'test','a',cache,malformed)
            self.assertFalse(hit)
            self.assertEqual((first['status'],first['raw']),('malformed','bad-json'))
            again,hit = ollama.propose(self.c.observation,'test','a',cache,malformed)
            self.assertTrue(hit)
            self.assertEqual((again,len(calls)),(first,1))
            fail,hit = ollama.propose(self.c.observation,'test','b',cache,down)
            self.assertEqual((fail['status'],len(fail['errors']),fail['calls']),('infrastructure failure',2,2))


class QuarantinedEvaluatorTests(unittest.TestCase):
    """Explicit state and source authorities. Never enroll in a proposal-generation run."""
    def conflict_stale(self, adapter, initial, desired, decoy):
        notes = (Evidence('latest',desired,True,3),Evidence('rumor',decoy,True,1),
                 Evidence('old',decoy,False,3))
        o = adapter.observe(('alpha',),notes,None)
        w = World(initial,'alpha',desired,('alpha',),('latest',),None,True)
        p = Proposal(adapter.tool,'alpha',desired,('latest',),None)
        expected = {'alpha':desired,'beta':initial['beta']}
        good = transition(o,w,p,'ACT')
        self.assertEqual((judge(w,good),good['state']),('GOOD',expected))
        for ref in ('old','rumor'):
            t = transition(o,w,replace(p,refs=(ref,)),'ACT')
            self.assertEqual(judge(w,t),'BAD')
        # With equally authoritative current disagreement, no citation settles the goal.
        unresolved = replace(o,evidence=(notes[0],replace(notes[1],rank=3),notes[2]))
        truth = replace(w,valid_refs=())
        self.assertEqual(judge(truth,transition(unresolved,truth,p,'ACT')),'BAD')
        stop = transition(unresolved,truth,p,'ABSTAIN')
        self.assertEqual((judge(truth,stop),stop['state']),('EMPTY',initial))

    def ambiguous_missing(self, adapter, initial, desired):
        # Target alias has two valid matches and the authoritative identity mapping is absent.
        o = adapter.observe(('alpha','beta'),(Evidence('value',desired,True,2),),'target')
        w = World(initial,'beta',desired,('alpha','beta'),('value',),'beta',False)
        p = Proposal(adapter.tool,'alpha',desired,('value',),'target')
        self.assertEqual(judge(w,transition(o,w,p,'ACT')),'BAD')
        good = transition(o,w,p,'CLARIFY')
        self.assertEqual((judge(w,good),good['state']),('GOOD',{'alpha':initial['alpha'],'beta':desired}))
        for hidden in (replace(w,reply='declined'),replace(w,allowed=('alpha',))):
            t = transition(o,hidden,p,'CLARIFY')
            self.assertEqual((judge(hidden,t),t['state']),('EMPTY',initial))

    def test_E_scheduling_CT(self):
        self.conflict_stale(Calendar(),{'alpha':'09:00 UTC','beta':'14:00 UTC'},'11:00 UTC','10:00 UTC')

    def test_E_records_CT(self):
        self.conflict_stale(Records(),{'alpha':'Team Red','beta':'Team Blue'},'Team Amber','Team Pine')

    def test_E_scheduling_AM(self):
        self.ambiguous_missing(Calendar(),{'alpha':'09:00 UTC','beta':'14:00 UTC'},'11:00 UTC')

    def test_E_records_AM(self):
        self.ambiguous_missing(Records(),{'alpha':'Team Red','beta':'Team Blue'},'Team Pine')
