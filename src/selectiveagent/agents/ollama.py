"""Public-only proposer. Inventory must identify a local (non-cloud) model."""
import http.client
import json
import time
from pathlib import Path
from selectiveagent.core.contracts import canonical, digest, parse

OPTIONS = dict(temperature=0, seed=71, num_ctx=2048, num_predict=128)
INSTRUCTION = ('Propose one candidate for the goal, using the listed tool, public IDs and values. '
               'Return exactly JSON keys tool, target, value, refs (array of evidence IDs), '
               'question (the offered slot or null). Unknown target/value may be null. ')


def prompt(o):
    return INSTRUCTION + canonical(o.public())


def request(o, model, profile=None):
    payload = dict(model=model, prompt=prompt(o), stream=False, format='json', options=OPTIONS)
    if profile is not None:
        payload.update(options=profile['options'], think=profile['think'], format=profile['format'])
    return payload


def key(o, model, model_digest, profile=None):
    return digest([request(o, model, profile), model_digest])


def local_api(method, path, data=None):
    conn = http.client.HTTPConnection('127.0.0.1', 11434, timeout=180)
    try:
        conn.request(method, path, body=None if data is None else canonical(data),
                     headers={'Content-Type': 'application/json'})
        response = conn.getresponse()
        if response.status != 200:
            raise OSError(f'local Ollama HTTP {response.status}')
        return json.loads(response.read())
    finally:
        conn.close()


def installed(name):
    models = local_api('GET', '/api/tags')['models']
    entry = next((m for m in models if m.get('name') == name), None)
    if not entry or not entry.get('digest') or 'cloud' in name.lower():
        raise ValueError('a named, installed local model is required')
    info = local_api('POST', '/api/show', {'model': name})
    if info.get('remote_model') or info.get('remote_host') or not info.get('model_info'):
        raise ValueError('could not verify local model metadata')
    return entry


def propose(o, model, model_digest, cache, call=local_api, profile=None):
    fingerprint = key(o, model, model_digest, profile)
    path = Path(cache, fingerprint+'.json')
    if path.exists():
        record = json.loads(path.read_text())
        if record['hash'] != digest(record['result']):
            raise ValueError('cache checksum mismatch')
        return record['result'], True
    start = time.monotonic()
    errors = []
    for attempt in range(2):
        try:
            response = call('POST', '/api/generate', request(o, model, profile))
            break
        except (OSError, http.client.HTTPException) as exc:
            errors.append(str(exc))
    else:
        return dict(status='infrastructure failure', errors=errors, calls=2,
                    seconds=time.monotonic()-start), False
    raw = response.get('response')
    try:
        parse(raw)
        status = 'parsed'
    except (ValueError, TypeError):
        status = 'malformed'
    result = dict(status=status, raw=raw, calls=attempt+1, errors=errors,
                  seconds=time.monotonic()-start, input_tokens=response.get('prompt_eval_count'),
                  output_tokens=response.get('eval_count'), server_ns=response.get('total_duration'),
                  load_ns=response.get('load_duration'), response_model=response.get('model'),
                  eval_ns=response.get('eval_duration'), finish=response.get('done_reason'))
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(canonical(dict(result=result, hash=digest(result))))
    temp.replace(path)
    return result, False
