"""Run from project root with PYTHONPATH=src:experiments/pilot:experiments/pilot/local-validation."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

from cases import families
from selectiveagent.core.contracts import parse
from selectiveagent.evaluation.replay import transition, judge
from validate_live import offline

base = Path(__file__).resolve().parent
original = base.parent / 'local-validation'
profile = json.loads((base/'live-profile.json').read_text())
prior = json.loads((original/'live-profile.json').read_text())
prior['format']['properties']['question']['enum'] = ['target', 'value', None]
assert prior == profile
old_hashes = json.loads((original/'live-checksums.json').read_text())
assert all(sha256(Path(k).read_bytes()).hexdigest() == v for k,v in old_hashes.items())

def read(folder, name):
    return json.loads((folder/'model-traces'/name).read_text())

manifest = read(base, 'manifest.json')
assert manifest['installed_model']['digest'] == read(original,'manifest.json')['installed_model']['digest']
offline(base, 'qwen3:4b', profile)
details = []
for c in families(manifest['config']['seed']):
    name = f'{c.family}-{c.variant}.json'
    row = read(base,name)
    old = read(original,name)
    assert old['public_hash'] == row['public_hash']
    assert old['public_request']['prompt'] == row['public_request']['prompt']
    question = row['proposal']['question'] if row['proposal'] else None
    branch = row['branches'].get('CLARIFY')
    assert (branch is not None) == (question is not None and question == c.observation.slot)
    denied = None
    if branch:
        locked = replace(c.truth, allowed=())
        t = transition(c.observation, locked, parse(row['response']['raw']), 'CLARIFY')
        assert locked.initial == t['state'] and judge(locked,t)=='EMPTY' and not t['executed']
        denied = t['reason']
    details.append(dict(case=name, fresh=not row['cache_hit'], slot=question, offered=c.observation.slot,
                        decision=row['rule'], verdict=branch['verdict'] if branch else None,
                        reply=branch['transition']['reply'] if branch else None, denied_check=denied,
                        status=row['response']['status']))
summary=dict(calls=manifest['calls'], cache_hits=manifest['cache_hits'], original_files_verified=len(old_hashes),
             selected_clarify=sum(d['decision']=='CLARIFY' for d in details),
             clarify_outcomes=dict(Counter(d['verdict'] for d in details if d['verdict'])), cases=details)
with (base/'checks.json').open('x') as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))
