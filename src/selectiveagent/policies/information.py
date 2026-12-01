"""Optimistic public value-of-information comparator."""
from collections import Counter
from itertools import product

from selectiveagent.policies.select import eligible_routes


def fit_intents(examples):
    """Count value frequencies from fit-family intents only."""
    counts = Counter()
    for observation, _, desired in examples:
        counts[observation.tool, desired] += 1
    return counts


def information_route(observation, proposal, priors):
    routes = eligible_routes(observation, proposal)
    if routes == ("ABSTAIN",) or proposal is None:
        return "ABSTAIN"
    current = [item for item in observation.evidence if item.current]
    authority = max((item.rank for item in current), default=None)
    values = {item.value for item in current if item.rank == authority}
    values = sorted(values.intersection(observation.values)) or observation.values
    intents = {(target, value): priors.get((observation.tool, value), 0) + 1
               for target, value in product(observation.targets, values)}
    total = sum(intents.values())
    if not total:
        return "ABSTAIN"
    act_loss = 5 * (total - intents.get((proposal.target, proposal.value), 0)) / total
    if "ACT" not in routes:
        act_loss = 1
    best = min(1, act_loss)
    if "CLARIFY" in routes:
        # Perfectly resolving the slot changes only the bound argument.
        position = 0 if observation.slot == "target" else 1
        fixed = proposal.value if position == 0 else proposal.target
        groups = Counter()
        for intent, count in intents.items():
            groups[intent[position]] += count
        remaining = sum(min(count, 5 * (count - intents.get(
            (answer, fixed) if position == 0 else (fixed, answer), 0)))
                        for answer, count in groups.items())
        if remaining / total + .25 < best:
            return "CLARIFY"
    return "ACT" if act_loss < 1 else "ABSTAIN"
