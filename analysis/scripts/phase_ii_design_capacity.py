"""Compare Phase II candidate designs on familiar simulated worlds without inference."""
from collections import defaultdict
from itertools import product
import json
from statistics import mean

from selectiveagent.core.contracts import public_rule
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.experiments.audit_v2_development import candidate
from selectiveagent.experiments.generate import DOMAINS, FAMILIAR, derive
from selectiveagent.experiments.phase_ii_probe import (
    LOSSES, SPLITS, cohort, exclusions, fingerprint, grounded, structural_support,
)
from selectiveagent.experiments.render_familiar_v2 import _render_family
from selectiveagent.policies.select import eligible_routes

REVISION = "phase-ii-design-capacity-v1"


def balanced_families():
    """Use each background profile once in each domain, split and cell."""
    signatures, ids = exclusions()
    for row, pair in cohort():
        signature, names = fingerprint(row, pair)
        signatures.add(signature)
        ids.update(names)
    for domain, split, cell, block in product(DOMAINS, SPLITS, FAMILIAR, range(16)):
        for attempt in range(128):
            seed = derive(REVISION, domain, split, cell, block, attempt)
            row = dict(domain=domain, split=split, cell=cell, block=block,
                       world_seed=seed, family_id=derive(REVISION, seed),
                       sibling_ids=[derive(REVISION, seed, index) for index in range(2)])
            pair = _render_family(row)
            signature, names = fingerprint(row, pair)
            if signature not in signatures and not ids.intersection(names):
                signatures.add(signature)
                ids.update(names)
                yield row, pair
                break
        else:
            raise ValueError("fresh-family duplicate retries exhausted")


def headroom(families):
    """Compare scripted public proposals under full or ACT-only hindsight."""
    strata = defaultdict(list)
    for row, pair in families:
        if row["split"] != "development":
            continue
        observation = pair[0].observation
        proposal = grounded(observation, candidate(observation))
        eligible = eligible_routes(observation, proposal)
        reference = public_rule(observation, proposal)
        full_routes = set(eligible)
        narrow_routes = ({"CLARIFY"} if reference == "CLARIFY" else
                         ({"ACT", "ABSTAIN"} & full_routes))
        def loss(case, route):
            _, verdict = replay_branch(case, proposal, route)
            return LOSSES[verdict] + .25 * (route == "CLARIFY")

        pair_full = min(mean(loss(case, route) for case in pair) for route in full_routes)
        pair_narrow = min(mean(loss(case, route) for case in pair) for route in narrow_routes)
        for case in pair:

            strata[row["domain"], row["cell"]].append((
                loss(case, reference), min(loss(case, route) for route in full_routes),
                min(loss(case, route) for route in narrow_routes), int(reference not in full_routes),
                pair_full, pair_narrow,
            ))
    result = {}
    for domain in DOMAINS:
        cells = {}
        for cell in FAMILIAR:
            b4, full, narrow, outside, pair_full, pair_narrow = zip(*strata[domain, cell])
            cells[cell] = dict(cases=len(b4), b4_loss=mean(b4), full_oracle=mean(full),
                               act_only_oracle=mean(narrow), b4_outside_common=sum(outside),
                               pair_common_full_oracle=mean(pair_full),
                               pair_common_act_only_oracle=mean(pair_narrow))
        result[domain] = dict(cells=cells, full_headroom=mean(
            row["b4_loss"] - row["full_oracle"] for row in cells.values()),
            act_only_headroom=mean(
                row["b4_loss"] - row["act_only_oracle"] for row in cells.values()),
            pair_common_full_headroom=mean(
                row["b4_loss"] - row["pair_common_full_oracle"] for row in cells.values()),
            pair_common_act_only_headroom=mean(
                row["b4_loss"] - row["pair_common_act_only_oracle"] for row in cells.values()))
    return result


def main():
    families = list(balanced_families())
    support = structural_support(families)
    failures = {route: {
        key: count for key, count in support.items()
        if f"/{route}/" in key and any(
            f"/{split}/" in key and count < floor
            for split, floor in (("fit", 10), ("calibration", 5)))
    } for route in ("ACT", "CLARIFY")}
    print(json.dumps(dict(
        revision=REVISION, families=len(families), siblings=2 * len(families),
        maximum_fresh_requests=len(families), maximum_http_attempts=2 * len(families),
        projected_median_inference_minutes=round(len(families) * 3.28 / 60, 2),
        structural_support=support, failed_support_floors=failures,
        public_scripted_headroom=headroom(families),
    ), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
