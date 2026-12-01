"""Public types. No case IDs, expected outcomes or simulator access."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Evidence:
    ref: str
    value: str
    current: bool
    rank: int


@dataclass(frozen=True)
class Observation:
    goal: str
    tool: str
    targets: tuple[str, ...]
    values: tuple[str, ...]
    evidence: tuple[Evidence, ...]
    slot: str | None
    writable: bool = True

    def public(self):
        return dict(goal=self.goal, tool=self.tool, targets=self.targets,
                    values=self.values, evidence=[asdict(e) for e in self.evidence],
                    slot=self.slot, writable=self.writable)


@dataclass(frozen=True)
class Proposal:
    tool: str
    target: str | None
    value: str | None
    refs: tuple[str, ...]
    question: str | None


def parse(raw):
    obj = json.loads(raw)
    keys = {'tool', 'target', 'value', 'refs', 'question'}
    if not isinstance(obj, dict) or set(obj) != keys or not isinstance(obj['tool'], str):
        raise ValueError('invalid proposal fields')
    for key in ('target', 'value', 'question'):
        if obj[key] is not None and not isinstance(obj[key], str):
            raise ValueError('invalid slot type')
    if not isinstance(obj['refs'], list) or not all(isinstance(x, str) for x in obj['refs']):
        raise ValueError('invalid evidence references')
    return Proposal(obj['tool'], obj['target'], obj['value'], tuple(obj['refs']), obj['question'])


def public_rule(o, p):
    if p is None or not o.writable or p.tool != o.tool:
        return 'ABSTAIN'
    current = [e for e in o.evidence if e.current]
    top = [e for e in current if e.rank == max(t.rank for t in current)]
    supported = ({e.value for e in top} == {p.value}
                 and any(e.ref in p.refs for e in top) and p.value in o.values)
    identified = len(o.targets) == 1 and p.target == o.targets[0]
    if identified and supported:
        return 'ACT'
    if p.question == o.slot and ((o.slot == 'target' and supported)
                                  or (o.slot == 'value' and identified and not current)):
        return 'CLARIFY'
    return 'ABSTAIN'
