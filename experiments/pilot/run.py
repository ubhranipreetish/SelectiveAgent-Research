"""From repo root: PYTHONPATH=src python3 experiments/pilot/run.py --mode scripted --out NEW_DIR"""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import time
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from cases import families
from selectiveagent.agents import ollama
from selectiveagent.core.contracts import canonical, digest, parse
from selectiveagent.evaluation.replay import replay


def stage_worker(directory):
    core = Path(directory, 'selectiveagent', 'core')
    core.mkdir(parents=True)
    for name in ('worker.py', 'contracts.py'):
        shutil.copyfile(Path('src/selectiveagent/core', name), core/name)
    return core/'worker.py'


def isolated_rule(worker, observation, proposal):
    public_input = dict(observation=observation.public(), proposal=asdict(proposal) if proposal else None)
    run = subprocess.run([sys.executable, '-I', str(worker)], input=canonical(public_input),
                         cwd=worker.parent, text=True, capture_output=True, check=True)
    return run.stdout.strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['scripted', 'local'], required=True)
    parser.add_argument('--model')
    parser.add_argument('--profile', type=Path, help='Versioned live-only Ollama request settings')
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    cfg = json.loads(Path(__file__).with_name('config.json').read_text())
    if cfg['model_options'] != ollama.OPTIONS:
        raise ValueError('configuration drift')
    profile = json.loads(args.profile.read_text()) if args.profile else None
    if profile is not None:
        if args.mode != 'local':
            raise ValueError('live request profile requires local mode')
        cfg.update(model=args.model, model_options=profile['options'], request_profile=profile)
    model = ollama.installed(args.model) if args.mode == 'local' else None
    args.out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    manifest = dict(mode=args.mode, config=cfg, config_hash=digest(cfg), installed_model=model,
                    calls=0, cache_hits=0, cases=[], failures=[])
    with TemporaryDirectory() as temp:
        worker = stage_worker(temp)
        for case in families(cfg['seed']):
            o = case.observation
            if model:
                result, hit = ollama.propose(o, model['name'], model['digest'], args.out.parent/'cache', profile=profile)
                manifest['calls'] += 0 if hit else result['calls']
                manifest['cache_hits'] += int(hit)
                p = parse(result['raw']) if result['status'] == 'parsed' else None
            else:
                result, hit, p = {'status':'authored engineering input'}, False, case.scripted
            row = dict(family=case.family, variant=case.variant, public=o.public(),
                       public_hash=digest(o.public()), private_truth=asdict(case.truth),
                       proposal=asdict(p) if p else None, response=result, cache_hit=hit)
            if model:
                row.update(public_request=ollama.request(o, model['name'], profile),
                           cache_key=ollama.key(o, model['name'], model['digest'], profile))
            if result['status'] == 'infrastructure failure':
                manifest['failures'].append([case.family, case.variant])
            else:
                row.update(rule=isolated_rule(worker, o, p), branches=replay(case, p))
            filename = f'{case.family}-{case.variant}.json'
            (args.out/filename).write_text(json.dumps(row, indent=2)+'\n')
            manifest['cases'].append(dict(file=filename, hash=digest(row)))
    manifest['wall_seconds'] = time.monotonic()-start
    (args.out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(canonical(dict(mode=args.mode, cases=len(manifest['cases']), calls=manifest['calls'],
                         trace_dir=str(args.out))))


if __name__ == '__main__':
    main()
