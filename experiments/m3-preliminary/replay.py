"""Offline Stage B policy comparison against the immutable E06 cohort."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from selectiveagent.agents.ollama import request
from selectiveagent.core.contracts import digest, parse
from selectiveagent.experiments.render_familiar_v2_1 import enrollment, render_family

ROOT = Path(__file__).resolve().parents[2]
E06 = ROOT / "experiments/m2-expansion"
MANIFEST_SHA = "7e8de72b7b7fa3ef361ad79ee5480c0f0f9b5c25ad8010c01c0bf795c4ef4837"


def check_inputs():
    manifest = (E06 / "sha256.txt").read_bytes()
    if sha256(manifest).hexdigest() != MANIFEST_SHA:
        raise ValueError("E06 manifest checksum mismatch")
    for line in manifest.decode().splitlines():
        expected, name = line.split(maxsplit=1)
        if sha256((E06 / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"changed E06 input {name}")


def cohort():
    check_inputs()
    lock = json.loads((E06 / "lock.json").read_text())
    records = json.loads((E06 / "results.json").read_text())["records"]
    by_sibling = {row["sibling_id"]: row for row in records}
    enrolled = {row["family_id"]: row for row in enrollment()}
    cases = []
    for family in lock["families"]:
        pair = render_family(enrolled[family["family_id"]])
        for case in pair:
            row = by_sibling.pop(case.sibling_id)
            if any(row[k] != family[k] for k in ("domain", "split", "family_id")):
                raise ValueError("E06 lineage mismatch")
            observation = case.observation
            fingerprint = digest(request(observation, lock["model"], lock["profile"]))
            if fingerprint != family["request_sha256"] or observation != pair[0].observation:
                raise ValueError("public observation mismatch")
            raw = row["raw"]
            proposal = parse(raw["raw"]) if raw["status"] == "parsed" else None
            cases.append((row, observation, proposal))
    if by_sibling or len(cases) != len(records):
        raise ValueError("incomplete E06 cohort")
    return cases


def main():
    from selectiveagent.policies.select import decide, eligible_routes, fit_priors
    from selectiveagent.policies.information import fit_intents, information_route

    cases = cohort()
    fits = [case for case in cases if case[0]["split"] == "fit"]
    priors = fit_priors(fits)
    fit_ids = {row["family_id"] for row, _, _ in fits}
    examples = defaultdict(list)
    for family in enrollment():
        if family["family_id"] in fit_ids:
            case = render_family(family)[0]
            examples[family["domain"]].append((case.observation, case.truth.intended, case.truth.desired))
    intents = {domain: fit_intents(rows) for domain, rows in examples.items()}
    totals = defaultdict(lambda: defaultdict(Counter))
    pairs = {}
    support = defaultdict(set)
    for row, obs, proposal in cases:
        domain = row["domain"]
        routes = decide(obs, proposal, priors[domain])
        routes["V"] = information_route(obs, proposal, intents[domain])
        if routes["B4"] != row["rule"]:
            raise ValueError("B4 decision differs from E06")
        family = row["family_id"]
        if pairs.setdefault(family, routes.copy()) != routes:
            raise ValueError("public-identical twins received different decisions")
        feasible = eligible_routes(obs, proposal)
        for route in feasible:
            if route != "ABSTAIN":
                key = "/".join((domain, row["split"], route, row["labels"][route]))
                support[key].add(family)
        if row["split"] != "development":
            continue
        routes["O"] = min(feasible, key=row["costs"].__getitem__)
        oracle_loss = row["costs"][routes["O"]]
        for policy, route in routes.items():
            if route in feasible and row["costs"][route] < oracle_loss:
                raise ValueError("feasible decision beats hindsight oracle")
            if route not in feasible and policy != "B1":
                raise ValueError(f"{policy} selected a route outside common feasibility")
        for policy, route in routes.items():
            metrics = totals[domain][policy]
            metrics["cases"] += 1
            metrics[route] += 1
            metrics["outside_common_feasibility"] += route not in feasible
            metrics[row["labels"][route]] += 1
            metrics["loss_sum"] += row["costs"][route]
    for policies in totals.values():
        for metrics in policies.values():
            metrics["mean_loss"] = metrics["loss_sum"] / metrics["cases"]
    result = dict(source_manifest_sha256=MANIFEST_SHA, families_checked=len(pairs),
                  fit_siblings=len(fits), temperature=1, branch_priors=priors,
                  eligible_family_support={key: len(families) for key, families in support.items()},
                  familiar_development=totals)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
