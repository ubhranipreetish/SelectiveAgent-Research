"""Isolated public-only rule entry. Run with -I from a staged public package."""
from pathlib import Path
import sys
import json

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from importlib.util import find_spec
    from selectiveagent.core.contracts import Evidence, Observation, parse, public_rule
    if find_spec('selectiveagent.evaluation') is not None:
        raise RuntimeError('private evaluator on public import path')
    payload = json.load(sys.stdin)
    fields = payload['observation']
    fields['evidence'] = tuple(Evidence(**e) for e in fields['evidence'])
    proposal = payload['proposal']
    print(public_rule(Observation(**fields), parse(json.dumps(proposal)) if proposal else None))
