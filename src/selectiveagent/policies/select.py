"""Public selector for the preliminary, T=1, low-support regime."""
from collections import Counter

from selectiveagent.core.contracts import public_rule

OUTCOMES = ("GOOD", "BAD", "EMPTY")
BRANCHES = ("ACT", "CLARIFY")


def fit_priors(fit_records):
    """Laplace smooth outcomes for publicly eligible branches of E06 fit siblings."""
    domains = {}
    for row, observation, proposal in fit_records:
        if row["split"] != "fit":
            raise ValueError("expected only fit rows")
        counts = domains.setdefault(row["domain"], {b: Counter() for b in BRANCHES})
        for branch in eligible_routes(observation, proposal):
            if branch == "ABSTAIN":
                continue
            outcome = row["labels"][branch]
            if outcome not in OUTCOMES:
                raise ValueError("unknown terminal outcome")
            counts[branch][outcome] += 1
    return {domain: {
        branch: {y: (counts[y] + 1) / (sum(counts.values()) + len(OUTCOMES))
                 for y in OUTCOMES}
        for branch, counts in branches.items()}
        for domain, branches in domains.items()}


def eligible_routes(o, p):
    """Hard public checks. The single reply may replace its named argument."""
    routes = ["ABSTAIN"]
    if p is None or not o.writable or p.tool != o.tool:
        return tuple(routes)
    target_ok = p.target in o.targets
    value_ok = p.value in o.values
    if p.question == o.slot and ((o.slot == "target" and o.targets and value_ok)
                                or (o.slot == "value" and o.values and target_ok)):
        routes.append("CLARIFY")
    if target_ok and value_ok:
        routes.append("ACT")
    return tuple(routes)


def decide(o, p, domain_priors):
    routes = eligible_routes(o, p)
    costs = {"ABSTAIN": 1}
    for route in routes[1:]:
        probabilities = domain_priors[route]
        costs[route] = (5 * probabilities["BAD"] + probabilities["EMPTY"]
                        + 0.25 * (route == "CLARIFY"))
    selected = min(routes, key=costs.__getitem__)
    conservative = "ABSTAIN"
    if "ACT" in routes and domain_priors["ACT"]["GOOD"] > 0.8:
        conservative = "ACT"
    return {"B0": "ABSTAIN", "B1": "ACT" if p is not None else "ABSTAIN",
            "B4": public_rule(o, p), "B5": conservative, "S": selected, "N": selected}
