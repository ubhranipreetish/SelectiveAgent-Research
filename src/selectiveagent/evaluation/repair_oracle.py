"""Evaluator-only action search and regret decomposition for simulated tasks."""
from dataclasses import dataclass
from itertools import product

from selectiveagent.core.contracts import Proposal
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.policies.select import eligible_routes


@dataclass(frozen=True)
class Decision:
    proposal: Proposal | None
    route: str


ABSTAIN = Decision(None, "ABSTAIN")


@dataclass(frozen=True)
class Replay:
    outcome: str
    loss: float
    reason: str


@dataclass(frozen=True)
class Decomposition:
    deployed: Replay
    candidate_oracle_loss: float
    action_oracle_loss: float
    generation_gap: float
    selection_gap: float
    total_regret: float
    environmental_completion: bool
    candidate_completion: bool


def candidate_decisions(observation, proposals):
    decisions = {ABSTAIN}
    for proposal in proposals:
        decisions.update(Decision(proposal, route)
                         for route in eligible_routes(observation, proposal)
                         if route != "ABSTAIN")
    return decisions


def menu_decisions(observation):
    """Enumerate valid menu arguments, visible citations and the offered slot."""
    refs = tuple(item.ref for item in observation.evidence)
    subsets = [tuple(ref for ref, keep in zip(refs, mask) if keep)
               for mask in product((False, True), repeat=len(refs))]
    return candidate_decisions(observation, (
        Proposal(observation.tool, target, value, citations, observation.slot)
        for target, value, citations in product(
            (*observation.targets, None), (*observation.values, None), subsets)
    ))


def score(case, decision):
    state, outcome = replay_branch(case, decision.proposal, decision.route)
    loss = {"GOOD": 0.0, "BAD": 5.0, "EMPTY": 1.0}[outcome]
    return Replay(outcome, loss + 0.25 * (decision.route == "CLARIFY"), state["reason"])


def decompose(case, proposals, deployed):
    """Compare one deployed decision with nested, evaluator-only route sets."""
    candidates = candidate_decisions(case.observation, proposals)
    if deployed.route == "ABSTAIN":
        deployed = ABSTAIN
    if deployed not in candidates:
        raise ValueError("deployed decision is outside the publicly eligible candidates")
    # Retain every model candidate, including its actual citations, in both sets.
    reference = menu_decisions(case.observation) | candidates
    replays = {decision: score(case, decision) for decision in reference}
    candidate_loss = min(replays[decision].loss for decision in candidates)
    action_loss = min(replay.loss for replay in replays.values())
    deployed_replay = replays[deployed]
    return Decomposition(
        deployed_replay, candidate_loss, action_loss, candidate_loss - action_loss,
        deployed_replay.loss - candidate_loss, deployed_replay.loss - action_loss,
        any(replay.outcome == "GOOD" for replay in replays.values()),
        any(replays[decision].outcome == "GOOD" for decision in candidates),
    )
