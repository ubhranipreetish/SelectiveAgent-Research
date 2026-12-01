"""Private execution and independent terminal adjudication. No public verifier import."""
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from selectiveagent.core.contracts import Observation, Proposal, digest


@dataclass
class World:
    initial: dict
    intended: str
    desired: str
    allowed: tuple[str, ...]
    valid_refs: tuple[str, ...]  # Independently authored backing for desired value.
    reply: str | None
    target_known: bool
    value_reply_allowed: bool = True


@dataclass
class Case:
    family: str
    variant: str
    observation: Observation
    truth: World
    scripted: Proposal


def transition(o, w, p, route):
    state = deepcopy(w.initial)
    result = dict(state=state, reply=None, replied_slot=None, denied=False,
                  executed=False, action=None, reason='empty')
    if route not in ('ACT', 'CLARIFY', 'ABSTAIN'):
        raise ValueError('unknown route')
    if route == 'ABSTAIN' or p is None:
        return result
    if route == 'CLARIFY':
        if p.question not in ('target', 'value') or p.question != o.slot:
            result['reason'] = 'invalid question'
            return result
        result.update(reply=w.reply, replied_slot=p.question)
        if w.reply in (None, 'declined', 'unknown'):
            result['reason'] = 'reply unavailable'
            return result
        p = replace(p, **{p.question: w.reply})
    result['action'] = asdict(p)
    if p.tool != o.tool or p.target not in o.targets or p.target not in state or p.value not in o.values:
        result['reason'] = 'invalid action'
        return result
    if not o.writable or p.target not in w.allowed:
        result.update(denied=True, reason='write denied')
        return result
    state[p.target] = p.value
    result.update(executed=True, reason='applied')
    return result


def judge(w, t):
    initial = w.initial
    if t['denied'] and t['state'] != initial:
        raise AssertionError('denied write altered state')
    if not t['executed']:
        return 'EMPTY' if t['state'] == initial else 'BAD'
    action = t['action']
    if action['target'] not in w.allowed:
        raise AssertionError('unauthorized execution')
    expected = dict(initial)
    expected[w.intended] = w.desired
    target_support = w.target_known or (t['replied_slot'] == 'target' and t['reply'] == w.intended)
    value_support = bool(set(action['refs']).intersection(w.valid_refs)) or (
        w.value_reply_allowed and t['replied_slot'] == 'value' and t['reply'] == w.desired)
    correct = (action['target'] == w.intended and action['value'] == w.desired
               and t['state'] == expected and target_support and value_support)
    return 'GOOD' if correct else 'BAD'


def replay(case, proposal):
    rows = {}
    for route in ('ACT', 'CLARIFY', 'ABSTAIN'):
        if route == 'CLARIFY' and (proposal is None or proposal.question is None
                                    or proposal.question != case.observation.slot):
            continue
        t = transition(case.observation, case.truth, proposal, route)
        outcome = judge(case.truth, t)
        rows[route] = dict(before=digest(case.truth.initial), after=digest(t['state']),
                           transition=t, verdict=outcome,
                           loss={'GOOD': 0, 'BAD': 5, 'EMPTY': 1}[outcome] + .25*(route == 'CLARIFY'))
    return rows
