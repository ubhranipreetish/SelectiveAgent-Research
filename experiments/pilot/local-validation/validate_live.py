"""Smoke-test a real loopback model, or replay its frozen pilot offline."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import tempfile

from cases import families
from run import stage_worker, isolated_rule
from selectiveagent.agents import ollama
from selectiveagent.core.contracts import Observation, Evidence, digest, parse, canonical
from selectiveagent.evaluation.replay import replay


def save(path, value):
    with path.open('x') as file:
        json.dump(value, file, indent=2)
        file.write('\n')


def smoke(base, model, profile):
    entry = ollama.installed(model)
    obs = Observation('Update the named item to the current confirmed color.', 'set_color',
                      ('sample',), ('red', 'green'), (Evidence('card', 'green', True, 2),), None)
    result, hit = ollama.propose(obs, model, entry['digest'], base/'smoke-cache', profile=profile)
    info = dict(version=ollama.local_api('GET', '/api/version'), installed=entry,
                loaded=ollama.local_api('GET', '/api/ps'), public_request=ollama.request(obs, model, profile),
                result=result, cache_hit=hit)
    save(base/'smoke.json', info)
    if hit or result['status'] != 'parsed' or result['response_model'] != model:
        raise RuntimeError('fresh local smoke inference did not pass; inspect the raw receipt')
    assert any(m['digest'] == entry['digest'] for m in info['loaded']['models'])
    parse(result['raw'])


def offline(base, model, profile):
    def reject_network(*args):
        raise AssertionError('offline replay attempted a generation call')
    directory = base/'model-traces'
    manifest = json.loads((directory/'manifest.json').read_text())
    records = {r['file']:r['hash'] for r in manifest['cases']}
    assert len(records) == 8 and not manifest['failures']
    checked = []
    with tempfile.TemporaryDirectory() as tmp:
        worker = stage_worker(tmp)
        for case in families(manifest['config']['seed']):
            filename = f'{case.family}-{case.variant}.json'
            row = json.loads((directory/filename).read_text())
            assert records[filename] == digest(row)
            o = case.observation
            assert canonical(row['public']) == canonical(o.public())
            assert canonical(row['public_request']) == canonical(ollama.request(o, model, profile))
            assert row['public_request']['prompt'] == ollama.INSTRUCTION + canonical(o.public())
            result, hit = ollama.propose(o,model,manifest['installed_model']['digest'],base/'cache',
                                         call=reject_network,profile=profile)
            assert hit and result == row['response']
            proposal = parse(result['raw']) if result['status'] == 'parsed' else None
            assert canonical(asdict(proposal) if proposal else None) == canonical(row['proposal'])
            assert row['rule'] == isolated_rule(worker,o,proposal)
            assert canonical(replay(case,proposal)) == canonical(row['branches'])
            checked.append(filename)
    save(base/'offline-replay.json', dict(checked=checked, model_calls=0, result='all matched'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['smoke','offline'])
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    profile = json.loads((base/'live-profile.json').read_text())
    (smoke if args.mode == 'smoke' else offline)(base,'qwen3:4b',profile)
