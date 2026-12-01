"""Evaluator-side M2 replay with an additional tool precondition."""

from selectiveagent.evaluation.familiar_reference import reference_verdict
from selectiveagent.evaluation.replay import transition


def replay_branch(case, proposal, route):
    result = transition(case.observation, case.truth, proposal, route)
    if result["executed"] and result["action"]["value"] == case.blocked_value:
        reason = {"reschedule": "room unavailable", "reassign": "team at capacity"}
        result.update(state=dict(case.truth.initial), executed=False,
                      reason=reason[case.observation.tool])
    return result, reference_verdict(case.observation, case.truth, result)
