"""Bounded familiar probe: four families per domain/split/cell, fixed before inference."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from selectiveagent.agents.ollama import installed, key, propose, request
from selectiveagent.core.contracts import digest, parse, public_rule
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.experiments.render_familiar_v2_1 import enrollment, render_family

MODEL = "qwen3:4b"
DIGEST = "359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7"
ROUTES = ("ACT", "CLARIFY", "ABSTAIN")
ROOT = Path(__file__).resolve().parent


def save(name, value):
    path = ROOT / name
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    if path.exists():
        if path.read_text() != payload:
            raise ValueError(f"receipt mismatch: {path}")
    else:
        with path.open("x") as out:
            out.write(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="require complete locked cache")
    args = parser.parse_args()
    profile = json.loads((ROOT / "profile.json").read_text())
    groups = defaultdict(list)
    for row in enrollment():
        groups[tuple(row[k] for k in ("domain", "split", "cell"))].append(row)
    chosen = []
    for _, rows in sorted(groups.items()):
        prior = min(rows, key=lambda row: digest(["e05", row["family_id"]]))
        remaining = sorted((row for row in rows if row != prior),
                           key=lambda row: digest(["e06", row["family_id"]]))
        chosen.extend([prior, *remaining[:3]])
    save("lock.json", dict(model=MODEL, digest=DIGEST, profile=profile, families=[
        dict(family_id=row["family_id"], domain=row["domain"], split=row["split"], cell=row["cell"],
             request_sha256=digest(request(render_family(row)[0].observation, MODEL, profile)))
        for row in chosen]))
    if not args.offline and installed(MODEL)["digest"] != DIGEST:
        raise ValueError("unexpected installed model digest")
    support = defaultdict(set)
    records, fit = [], defaultdict(list)
    statuses = Counter()
    losses = {"GOOD": 0, "BAD": 5, "EMPTY": 1}
    for row in chosen:
        left, right = render_family(row)
        o = left.observation
        assert o == right.observation, "siblings must have identical public input"
        cache = ROOT / "cache"
        if args.offline and not (cache / f"{key(o, MODEL, DIGEST, profile)}.json").is_file():
            raise ValueError("missing locked response")
        raw, _ = propose(o, MODEL, DIGEST, cache, profile=profile)
        if raw["status"] == "infrastructure failure":
            raise RuntimeError(f'{row["family_id"]}: {raw["errors"]}')
        statuses[raw["status"]] += 1
        p = parse(raw["raw"]) if raw["status"] == "parsed" else None
        available = ["ABSTAIN"]
        if p is not None:
            available.append("ACT")
            if p.question is not None and p.question == o.slot:
                available.append("CLARIFY")
        for c in (left, right):
            labels = {route: replay_branch(c, p, route)[1] for route in available}
            for route, label in labels.items():
                support["/".join(row[k] for k in ("domain", "split")) + f"/{route}/{label}"].add(row["family_id"])
            nuisance = (len(o.goal), len(o.targets), len(o.values), len(o.evidence))
            costs = {r: losses[v] + .25 * (r == "CLARIFY") for r, v in labels.items()}
            if row["split"] == "fit":
                fit[nuisance].append(costs)
            records.append(dict(family_id=c.family_id, sibling_id=c.sibling_id, split=row["split"],
                                domain=row["domain"], nuisance=nuisance, raw=raw, labels=labels,
                                costs=costs, rule=public_rule(o, p)))
    prior = [cost for subset in fit.values() for cost in subset]
    for r in records:
        subset = fit.get(r["nuisance"], prior)
        r["nuisance_route"] = min(r["costs"], key=lambda route: (
            sum(cost.get(route, cost["ABSTAIN"]) for cost in subset),
            -ROUTES.index(route)))
    development = [r for r in records if r["split"] == "development"]
    save("results.json", dict(statuses=statuses, records=records,
                            support={k: len(v) for k, v in sorted(support.items())},
                            development_mean_loss={method: sum(r["costs"][r[method]]
                                                                for r in development) / len(development)
                                                   for method in ("rule", "nuisance_route")}))


if __name__ == "__main__":
    main()
