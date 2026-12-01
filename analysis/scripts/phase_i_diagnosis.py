"""Aggregate Phase I diagnostic evidence without exporting evaluator cases."""
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from selectiveagent.core.contracts import Proposal, public_rule
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.experiments.audit_v2_development import candidate
from selectiveagent.experiments.render_familiar_v2 import _render_family
from selectiveagent.policies.select import eligible_routes

ROOT = Path(__file__).resolve().parents[2]
ROUTES = ("ACT", "CLARIFY")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def can_complete(case):
    """Evaluator-side proposal ceiling with a single menu-valued clarification."""
    obs = case.observation
    refs = case.truth.valid_refs
    for target, value in product(obs.targets, obs.values):
        proposal = Proposal(obs.tool, target, value, refs, obs.slot)
        for route in eligible_routes(obs, proposal):
            if route != "ABSTAIN" and replay_branch(case, proposal, route)[1] == "GOOD":
                return True
    return False


def proposal_ceiling(group):
    counts = Counter()
    rule = Counter()
    for row in group:
        case = next(c for c in _render_family(row) if c.sibling_id == row["sibling_id"])
        scripted = candidate(case.observation)
        route = public_rule(case.observation, scripted)
        rule[replay_branch(case, scripted, route)[1]] += 1
        truth = case.truth
        permitted = replace(case, truth=replace(truth, allowed=tuple(truth.initial)))
        unblocked = replace(case, blocked_value=None)
        fully_open = replace(permitted, blocked_value=None)
        for key, variant in (
            ("actual_world", case),
            ("allow_all_writes", permitted),
            ("remove_tool_precondition", unblocked),
            ("allow_all_writes_and_remove_precondition", fully_open),
        ):
            counts[key] += can_complete(variant)
    return dict(counts), dict(rule)


def main():
    run = ROOT / "runs/stage-c-pilot/results.json"
    receipt = json.loads((ROOT / "experiments/evidence_shift/preliminary-summary.json").read_text())
    if digest(run) != receipt["result_sha256"]:
        raise ValueError("Phase I locked result digest mismatch")
    fit_receipt = ROOT / "experiments/m3-preliminary/results.json"
    config = json.loads((ROOT / "configs/stage-c-pilot.json").read_text())
    if digest(fit_receipt) != config["sha256"][str(fit_receipt.relative_to(ROOT))]:
        raise ValueError("frozen familiar fit receipt digest mismatch")
    fit = json.loads(fit_receipt.read_text())
    support = fit["eligible_family_support"]
    rows = json.loads(run.read_text())["rows"]
    groups = defaultdict(list)
    for row in rows:
        key = "/".join(row[key] for key in ("split", "domain", "cell"))
        groups[key].append(row)

    cells = {}
    for key, group in sorted(groups.items()):
        cell = {"cases": len(group), "families": len({r["family_id"] for r in group})}
        for name in ("B0", "B4", "S", "O"):
            outcomes = [r["outcomes"][r["routes"][name]] for r in group]
            cell[name] = {
                "mean_loss": sum(o["loss"] for o in outcomes) / len(outcomes),
                "outcomes": dict(Counter(o["outcome"] for o in outcomes)),
                "routes": dict(Counter(r["routes"][name] for r in group)),
            }
        ceiling, scripted_rule = proposal_ceiling(group)
        cell["menu_exhaustive_proposal_ceiling"] = ceiling
        cell["scripted_public_proposer_B4_outcomes"] = scripted_rule
        cell["branches"] = {}
        for route in ROUTES:
            available = [r for r in group if route in r["outcomes"]]
            outcomes = Counter(r["outcomes"][route]["outcome"] for r in available)
            families = defaultdict(set)
            for r in available:
                if route in r["eligible"]:
                    families[r["outcomes"][route]["outcome"]].add(r["family_id"])
            cell["branches"][route] = {
                "scored_cases": len(available),
                "publicly_eligible_cases": sum(route in r["eligible"] for r in available),
                "scored_outcomes": dict(outcomes),
                "first_terminal_reason": dict(Counter(r["outcomes"][route]["reason"] for r in available)),
                "eligible_outcome_families": {k: len(v) for k, v in sorted(families.items())},
            }
        cells[key] = cell

    twins = defaultdict(list)
    for row in rows:
        twins[row["family_id"]].append(row)
    divergent = Counter()
    for pair in twins.values():
        if len(pair) != 2 or pair[0]["eligible"] != pair[1]["eligible"]:
            raise ValueError("unexpected family structure")
        a, b = pair
        for route in ROUTES:
            if route in a["eligible"] and a["outcomes"][route]["outcome"] != b["outcomes"][route]["outcome"]:
                divergent["/".join((a["split"], a["domain"], route))] += 1

    counts = {}
    for domain in ("scheduling", "task_management"):
        for split, floor in (("fit", 10), ("calibration", 5)):
            for branch in ROUTES:
                prefix = f"{domain}/{split}/{branch}"
                counts[prefix] = dict(
                    floor=floor,
                    outcome_families={label: support.get(f"{prefix}/{label}", 0)
                                      for label in ("GOOD", "BAD", "EMPTY")},
                )
    print(json.dumps({
        "locked_result_sha256": digest(run),
        "fit_receipt_sha256": digest(fit_receipt),
        "eligible_familiar_support": counts,
        "cells": cells,
        "eligible_twin_outcome_disagreements": dict(divergent),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
