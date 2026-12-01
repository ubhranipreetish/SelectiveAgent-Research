"""Disposable Phase III cohort and evaluator-side feasibility receipt."""
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import product
import json

from selectiveagent.evaluation.repair_oracle import menu_decisions, score
from selectiveagent.experiments.generate import DOMAINS, derive
from selectiveagent.experiments.phase_ii_probe import cohort as phase_ii_cohort, exclusions, fingerprint
from selectiveagent.experiments.render_familiar_v2 import _render_family

REVISION = "phase-iii-disposable-repair-v1"
# Cases carry only the public observation into proposer inputs.
DESIGN = {
    "clean": (("clean", "supported", 0),) * 4,
    "single": (("C", "source_precedence", 0), ("T", "superseded_source", 0),
               ("A", "resolvable_target", 1), ("M", "recoverable_value", 0)),
    "combined": (("C+T", "authoritative_replacement", 0),) * 2
                + (("A+T", "ambiguous_target_with_stale_source", 0),) * 2,
    "blocked": (("M", "unrecoverable_value", 4), ("A", "declined_target_reply", 5),
                ("clean", "insufficient_permission", 0), ("clean", "hidden_precondition", 2)),
}


def cohort():
    """Enroll fixed disposable cases, rejecting known prior signatures and identifiers."""
    signatures, ids = exclusions()
    for historical, pair in phase_ii_cohort():
        signature, names = fingerprint(historical, pair)
        signatures.add(signature)
        ids.update(names)
    for domain, arm in product(DOMAINS, DESIGN):
        for index, (cell, scenario, block) in enumerate(DESIGN[arm]):
            for attempt in range(128):
                seed = derive(REVISION, domain, arm, index, attempt)
                family = derive(REVISION, "family", seed)
                row = dict(domain=domain, split="disposable", arm=arm, cell=cell,
                           scenario=scenario, block=block, world_seed=seed, family_id=family,
                           sibling_ids=[derive(REVISION, "sibling", family, j) for j in range(2)])
                pair = _render_family(row)
                if "T" in cell.split("+"):
                    # A stale claim conflicts with the winning current claim.
                    observation = pair[0].observation
                    alternate = next(value for value in observation.values
                                     if value != pair[0].truth.desired)
                    observation = replace(observation, evidence=tuple(
                        item if item.current else replace(item, value=alternate)
                        for item in observation.evidence))
                    pair = tuple(replace(case, observation=observation) for case in pair)
                first, second = pair
                permission_twins = arm in {"clean", "combined"} and index == 0
                if not permission_twins:
                    allowed = () if scenario == "insufficient_permission" else tuple(first.truth.initial)
                    pair = tuple(replace(case, truth=replace(case.truth, allowed=allowed),
                                         variant_change="replicate") for case in pair)
                elif first.truth.allowed == second.truth.allowed:
                    raise ValueError("permission twin assignment is identical")
                signature, names = fingerprint(row, pair)
                if signature in signatures or ids.intersection(names):
                    continue
                signatures.add(signature)
                ids.update(names)
                yield row, pair
                break
            else:
                raise ValueError("disposable duplicate retries exhausted")


def structural_summary(families=None):
    """Count supported completion by independent family, without model outputs."""
    domains = defaultdict(Counter)
    for row, pair in cohort() if families is None else families:
        observation = pair[0].observation
        decisions = menu_decisions(observation)
        scores = [[score(case, decision) for case in pair] for decision in decisions]
        counts = domains[row["domain"]]
        counts["families"] += 1
        counts["siblings"] += len(pair)
        counts[f'{row["arm"]}_families'] += 1
        counts["hidden_permission_twins"] += pair[0].truth.allowed != pair[1].truth.allowed
        counts["solvable_families"] += any(item.outcome == "GOOD" for items in scores for item in items)
        counts["all_siblings_jointly_solvable_families"] += any(
            all(item.outcome == "GOOD" for item in items) for items in scores)
        counts["clarification_good_families"] += any(
            decision.route == "CLARIFY" and any(item.outcome == "GOOD" for item in items)
            for decision, items in zip(decisions, scores))
    return dict(domains)


if __name__ == "__main__":
    print(json.dumps(structural_summary(), indent=2, sort_keys=True))
