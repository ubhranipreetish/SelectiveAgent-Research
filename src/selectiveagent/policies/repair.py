"""Public-only proposal feedback and candidate selection."""
from selectiveagent.core.contracts import Proposal, public_rule
from selectiveagent.policies.select import eligible_routes


def authoritative(observation):
    current = [source for source in observation.evidence if source.current]
    rank = max((source.rank for source in current), default=None)
    return [source for source in current if source.rank == rank]


def feedback(observation, proposal):
    if proposal is None:
        return ("malformed_proposal",)
    top = authoritative(observation)
    visible = {source.ref: source for source in observation.evidence}
    checks = {
        "wrong_tool": proposal.tool != observation.tool,
        "target_outside_menu": proposal.target not in observation.targets,
        "value_outside_menu": proposal.value not in observation.values,
        "unknown_citation": any(ref not in visible for ref in proposal.refs),
        "stale_citation": any(ref in visible and not visible[ref].current for ref in proposal.refs),
        "unresolved_conflict": len({source.value for source in top}) > 1,
        "missing_current_support": not any(source.value == proposal.value
                                           and source.ref in proposal.refs for source in top),
        "invalid_question": proposal.question is not None and proposal.question != observation.slot,
    }
    return tuple(code for code, failed in checks.items() if failed)


def select_candidate(observation, proposals):
    """Rank B4-sanctioned actions first and retain the initial proposal on ties."""
    rank = {"ABSTAIN": 0, "CLARIFY": 1, "ACT": 2}
    candidates = []
    for proposal in proposals:
        route = public_rule(observation, proposal)
        if route in eligible_routes(observation, proposal):
            candidates.append((proposal, route))
    return max([(None, "ABSTAIN"), *candidates], key=lambda pair: rank[pair[1]])


def deterministic(observation):
    top = authoritative(observation)
    values = {source.value for source in top}
    target = observation.targets[0] if len(observation.targets) == 1 else None
    value = next(iter(values)) if len(values) == 1 else None
    return Proposal(observation.tool, target, value, tuple(source.ref for source in top),
                    observation.slot)
