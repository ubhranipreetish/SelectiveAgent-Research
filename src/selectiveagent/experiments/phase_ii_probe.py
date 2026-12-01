"""Bounded familiar-only Phase II diagnostic with an explicit request lock."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from selectiveagent.agents.ollama import installed, key, propose, request
from selectiveagent.core.contracts import Proposal, digest, parse, public_rule
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.experiments.generate import DOMAINS, FAMILIAR, derive
from selectiveagent.experiments.render_familiar import observation_signature
from selectiveagent.experiments.render_familiar_v2 import _render_family
from selectiveagent.experiments import render_familiar_v2, render_familiar_v2_1
from selectiveagent.experiments.render_stage_c import reserved_m1
from selectiveagent.policies.select import eligible_routes

ROOT = Path(__file__).resolve().parents[3]
REVISION = "phase-ii-familiar-probe-v1"
SPLITS = ("fit", "calibration", "development")
LOSSES = {"GOOD": 0, "BAD": 5, "EMPTY": 1}
HISTORICAL_MANIFEST = ROOT / "data/manifests/phase-i-sealed-exclusions.json"


def _signature_hash(signature):
    return digest(["normalized-observation-v1", signature])


def _identifier_hash(identifier):
    return digest(["lineage-identifier-v1", identifier])


def grounded(observation, proposal):
    """Correct only publicly determinate arguments of a parsed proposal."""
    if proposal is None:
        return None
    current = [item for item in observation.evidence if item.current]
    rank = max((item.rank for item in current), default=None)
    top = [item for item in current if item.rank == rank]
    supported = {item.value for item in top}
    refs = tuple(ref for ref in proposal.refs if ref in {item.ref for item in observation.evidence})
    value = proposal.value
    if len(supported) == 1 and top[0].value in observation.values:
        value = top[0].value
        refs = tuple(item.ref for item in top)
    target = observation.targets[0] if len(observation.targets) == 1 else proposal.target
    return replace(proposal, target=target, value=value, refs=refs)


def fingerprint(row, pair):
    case = pair[0]
    observation = case.observation
    if pair[1].observation != observation:
        raise ValueError("siblings must share public inputs")
    signature = _signature_hash(str(observation_signature(observation)))
    names = {row["family_id"], row["world_seed"], *row["sibling_ids"], *case.truth.initial,
             *(item.ref for item in observation.evidence)}
    return signature, {_identifier_hash(name) for name in names}


def sealed_exclusion_manifest(raw_path):
    """Owner-side export and verification of hashed historical overlap keys."""
    summary = json.loads((ROOT / "experiments/evidence_shift/preliminary-summary.json").read_text())
    raw = raw_path.read_bytes()
    if sha256(raw).hexdigest() != summary["result_sha256"]:
        raise ValueError("Phase I result hash mismatch")
    unique = {row["family_id"]: row for row in json.loads(raw)["rows"]}
    if len(unique) != summary["families"]:
        raise ValueError("Phase I family count mismatch")
    signatures, ids = set(), set()
    for row in unique.values():
        signature, names = fingerprint(row, _render_family(row))
        signatures.add(signature)
        ids.update(names)
    return {"version": 1, "source_result_sha256": summary["result_sha256"],
            "family_count": len(unique), "observation_hashes": sorted(signatures),
            "identifier_hashes": sorted(ids)}


def exclusions():
    manifest = json.loads(HISTORICAL_MANIFEST.read_text())
    summary = json.loads((ROOT / "experiments/evidence_shift/preliminary-summary.json").read_text())
    if (manifest["version"] != 1 or manifest["source_result_sha256"] != summary["result_sha256"]
            or manifest["family_count"] != summary["families"]):
        raise ValueError("Phase I exclusion manifest provenance mismatch")
    raw_path = ROOT / "runs/stage-c-pilot/results.json"
    if raw_path.exists() and sealed_exclusion_manifest(raw_path) != manifest:
        raise ValueError("Phase I exclusion manifest differs from locked evaluator run")
    signatures = set(manifest["observation_hashes"])
    ids = set(manifest["identifier_hashes"])
    reserved_signatures, reserved_ids = reserved_m1()
    signatures.update(map(_signature_hash, reserved_signatures))
    ids.update(map(_identifier_hash, reserved_ids))
    for renderer in (render_familiar_v2, render_familiar_v2_1):
        for row in renderer.enrollment():
            signature, names = fingerprint(row, renderer.render_family(row))
            signatures.add(signature)
            ids.update(names)
    return signatures, ids


def cohort():
    signatures, ids = exclusions()
    for domain, split, cell in product(DOMAINS, SPLITS, FAMILIAR):
        phase = int(derive(REVISION, domain, split, cell), 16) % 16
        for index, mask in enumerate((0, 11, 13, 6)):
            for attempt in range(128):
                seed = derive(REVISION, domain, split, cell, index, attempt)
                row = dict(domain=domain, split=split, cell=cell, block=phase ^ mask,
                           world_seed=seed, family_id=derive(REVISION, seed),
                           sibling_ids=[derive(REVISION, seed, k) for k in range(2)])
                pair = _render_family(row)
                signature, names = fingerprint(row, pair)
                if signature not in signatures and not ids.intersection(names):
                    signatures.add(signature)
                    ids.update(names)
                    yield row, pair
                    break
            else:
                raise ValueError("fresh-family duplicate retries exhausted")


def structural_support(families, *, apply_grounding=True):
    """Upper-bound modeled classes across every menu-value and citation subset."""
    support = defaultdict(set)
    for row, siblings in families:
        observation = siblings[0].observation
        visible = tuple(item.ref for item in observation.evidence)
        citations = [tuple(ref for ref, keep in zip(visible, mask) if keep)
                     for mask in product((False, True), repeat=len(visible))]
        # The unbound argument may be absent and replaced by the one reply.
        options = product((*observation.targets, None), (*observation.values, None), citations)
        for target, value, refs in options:
            proposal = Proposal(observation.tool, target, value, refs, observation.slot)
            if apply_grounding:
                proposal = grounded(observation, proposal)
            for route in eligible_routes(observation, proposal):
                if route == "ABSTAIN":
                    continue
                for case in siblings:
                    label = replay_branch(case, proposal, route)[1]
                    support[row["domain"], row["split"], route, label].add(row["family_id"])
    return {"/".join(parts): len(support[parts]) for parts in
            product(DOMAINS, SPLITS, ("ACT", "CLARIFY"), LOSSES)}


def observable(observation, proposal):
    current = [entry for entry in observation.evidence if entry.current]
    top_rank = max((entry.rank for entry in current), default=None)
    top = [entry for entry in current if entry.rank == top_rank]
    return (
        len(observation.targets),
        len({entry.value for entry in top}),
        any(not entry.current for entry in observation.evidence),
        any(item.ref in proposal.refs and item.value == proposal.value for item in top),
        proposal.question,
    )


def diagnostic(data):
    """Families for support, fixed proposals for B4 and hindsight, fit-only Brier check."""
    groups = defaultdict(list)
    for row in data:
        groups[row["arm"], row["domain"]].append(row)
    output = {}
    for (arm, domain), rows in sorted(groups.items()):
        fit = defaultdict(Counter)
        buckets = defaultdict(Counter)
        support = defaultdict(set)
        scores = defaultdict(list)
        for row in rows:
            for route, label in row["labels"].items():
                support[row["split"], route, label].add(row["family_id"])
                if row["split"] == "fit":
                    fit[route][label] += 1
                    buckets[route, row["features"]][label] += 1
        dev = [row for row in rows if row["split"] == "development"]
        b4 = oracle = 0
        for row in dev:
            loss = {route: LOSSES[label] + .25 * (route == "CLARIFY")
                    for route, label in row["labels"].items()}
            b4 += row["b4_loss"]
            oracle += min(loss.values())
            for route in ("ACT", "CLARIFY"):
                if route not in loss:
                    continue
                y = row["labels"][route]
                for name, counts in (("prior", fit[route]), ("public_bucket", buckets.get(
                        (route, row["features"]), fit[route]))):
                    scores[route, name].append(sum(
                        ((counts[label] + 1) / (sum(counts.values()) + 3) - (label == y)) ** 2
                        for label in LOSSES))
        counts = {
            f"{split}/{route}/{outcome}": len(support[split, route, outcome])
            for split, route, outcome in product(SPLITS, ("ACT", "CLARIFY"), LOSSES)
        }
        output[f"{arm}/{domain}"] = dict(
            development_cases=len(dev), b4_mean=b4 / len(dev), oracle_mean=oracle / len(dev),
            oracle_headroom=(b4 - oracle) / len(dev),
            development_b4_outside_common_routes=sum(row["b4_outside"] for row in dev),
            family_support=counts,
            fit_floor_pass=all(v >= 10 for k, v in counts.items() if k.startswith("fit/")),
            calibration_floor_pass=all(v >= 5 for k, v in counts.items() if k.startswith("calibration/")),
            development_brier={"/".join(k): sum(v) / len(v) for k, v in scores.items()},
            development_public_buckets=len({row["features"] for row in dev if row["features"]}),
        )
    return output


def save(path, value):
    contents = json.dumps(value, indent=2, sort_keys=True) + "\n"
    with path.open("x") as handle:
        handle.write(contents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "live", "offline", "capacity"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--lock-sha256")
    args = parser.parse_args()
    cfg = json.loads((ROOT / "experiments/m2-expansion/lock.json").read_text())
    model, model_digest, profile = (cfg[field] for field in ("model", "digest", "profile"))
    families = list(cohort())
    manifest = dict(revision=REVISION, model=model, digest=model_digest, profile=profile,
                    requests=[dict(family_id=row["family_id"], domain=row["domain"], split=row["split"],
                                   cell=row["cell"], fingerprint=digest(request(
                                       pair[0].observation, model, profile)))
                              for row, pair in families])
    if args.mode == "capacity":
        print(json.dumps({arm: structural_support(families, apply_grounding=(arm == "grounded"))
                          for arm in ("original", "grounded")}, indent=2, sort_keys=True))
        return
    lock = args.directory / "lock.json"
    if args.mode == "prepare":
        args.directory.mkdir(parents=True, exist_ok=True)
        save(lock, manifest)
        print(sha256(lock.read_bytes()).hexdigest())
        return
    raw = lock.read_bytes()
    if sha256(raw).hexdigest() != args.lock_sha256 or json.loads(raw) != manifest:
        raise ValueError("expected committed lock hash and identical regenerated manifest")
    if args.mode == "live":
        capacity = structural_support(families)
        if any(count < (10 if "/fit/" in name else 5) for name, count in capacity.items()
               if "/fit/" in name or "/calibration/" in name):
            raise ValueError("structural class support falls below the frozen floors")
        if installed(model)["digest"] != model_digest:
            raise ValueError("installed model drift")
    cache = args.directory / "cache"
    cache.mkdir(exist_ok=True)
    data = []
    statuses = Counter()
    for row, pair in families:
        observation = pair[0].observation
        if args.mode == "offline" and not (cache / f"{key(observation, model, model_digest, profile)}.json").is_file():
            raise ValueError("missing locked cache")
        receipt, _ = propose(observation, model, model_digest, cache, profile=profile)
        if receipt["status"] == "infrastructure failure":
            raise RuntimeError("probe incomplete; resume with its unchanged lock")
        statuses[receipt["status"]] += 1
        proposal = parse(receipt["raw"]) if receipt["status"] == "parsed" else None
        for arm, fixed in (("original", proposal), ("grounded", grounded(observation, proposal))):
            for case in pair:
                routes = eligible_routes(observation, fixed)
                labels = {route: replay_branch(case, fixed, route)[1] for route in routes}
                b4 = public_rule(observation, fixed)
                verdict = labels.get(b4)
                if verdict is None:
                    verdict = replay_branch(case, fixed, b4)[1]
                data.append(dict(family_id=row["family_id"], domain=row["domain"],
                                 split=row["split"], arm=arm, labels=labels,
                                 features=observable(observation, fixed) if fixed else (),
                                 b4_outside=b4 not in routes,
                                 b4_loss=LOSSES[verdict] + .25 * (b4 == "CLARIFY")))
    print(json.dumps(dict(statuses=statuses, groups=diagnostic(data)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
