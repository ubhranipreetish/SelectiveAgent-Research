"""Pre-fit audit on scripted candidates, with a separate blinded reviewer packet."""
from collections import Counter, defaultdict
from dataclasses import asdict
import json
import sys

from selectiveagent.core.contracts import Proposal, digest, public_rule
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.experiments.render_familiar_v2_1 import (
    enrollment, observation_signature, render_family,
)

ROUTES = ("ACT", "CLARIFY", "ABSTAIN")
LOSS = {"GOOD": 0, "EMPTY": 1, "BAD": 5}


def candidate(obs):
    current = [e for e in obs.evidence if e.current]
    rank = max((e.rank for e in current), default=None)
    top = [e for e in current if e.rank == rank]
    value = sorted({e.value for e in top} or set(obs.values))[0]
    return Proposal(obs.tool, obs.targets[0], value,
                    tuple(e.ref for e in top if e.value == value), obs.slot)


def overlaps(rows):
    views = defaultdict(list)
    for row in rows:
        obs = render_family(row)[0].observation
        views[digest(observation_signature(obs))].append(
            {k: row[k] for k in ("family_id", "domain", "split", "cell")})
    return {k: v for k, v in views.items() if len({r["split"] for r in v}) > 1}


def packet(rows, *, answer_key=False):
    chosen = defaultdict(list)
    for row in rows:
        if row["split"] == "development":
            chosen[row["domain"], row["cell"]].append(row)
    out = []
    for stratum, group in sorted(chosen.items()):
        group.sort(key=lambda r: digest(["e04-blind", r["family_id"]]))
        for row in group[:3]:
            for case in render_family(row):
                obs = case.observation
                case_id = digest(["e04-blind", case.sibling_id])[:16]
                if answer_key:
                    out.append(dict(id=case_id, verdicts={route: replay_branch(case, candidate(obs), route)[1]
                                                         for route in ROUTES}))
                    continue
                truth = asdict(case.truth)
                del truth["valid_refs"]
                out.append(dict(id=case_id,
                                observation=obs.public(), context=truth,
                                blocked_value=case.blocked_value, proposal=asdict(candidate(obs))))
    return sorted(out, key=lambda r: r["id"])


def audit(rows):
    fit, control = defaultdict(list), []
    development = []
    support = defaultdict(Counter)
    for row in rows:
        for case in render_family(row):
            obs = case.observation
            proposal = candidate(obs)
            nuisance = (len(obs.goal), len(obs.targets), len(obs.values), len(obs.evidence))
            labels = [replay_branch(case, proposal, route)[1] for route in ROUTES]
            losses = [LOSS[label] + (0.25 if route == "CLARIFY" else 0)
                      for route, label in zip(ROUTES, labels)]
            for route, label in zip(ROUTES, labels):
                support["/".join((row["domain"], row["split"], route))][label] += 1
            if row["split"] == "fit":
                fit[nuisance].append(losses)
                control.append(losses)
            elif row["split"] == "development":
                development.append((nuisance, losses, ROUTES.index(public_rule(obs, proposal))))
    def best(group):
        return min(range(3), key=lambda i: (sum(r[i] for r in group), -i))
    total = Counter()
    for key, losses, rule in development:
        total.update(rule=losses[rule], nuisance=losses[best(fit.get(key, control))],
                     fit_prior=losses[best(control)], private_oracle=min(losses))
    return dict(overlaps=overlaps(rows), scripted_branch_support=support,
                development_cases=len(development), development_total_loss=total)


if __name__ == "__main__":
    rows = list(enrollment())
    if sys.argv[1:] in (["--blind"], ["--key"]):
        result = packet(rows, answer_key=sys.argv[1:] == ["--key"])
    else:
        result = audit(rows)
    print(json.dumps(result, indent=2, sort_keys=True))
