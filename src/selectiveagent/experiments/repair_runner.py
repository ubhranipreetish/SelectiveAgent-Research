"""Dependency-injected disposable repair pilot with a shared local request budget."""
from dataclasses import asdict
from hashlib import sha256

from selectiveagent.agents.ollama import request
from selectiveagent.core.contracts import canonical, parse
from selectiveagent.evaluation.repair_oracle import Decision, decompose
from selectiveagent.policies.repair import deterministic, feedback, select_candidate


def retry_request(observation, proposal, model, profile, diagnostics):
    payload = request(observation, model, profile)
    payload["prompt"] += "\nReconsider the initial proposal and return a full replacement JSON.\n"
    payload["prompt"] += canonical({
        "initial_proposal": asdict(proposal) if proposal is not None else None,
        "review": diagnostics,
    })
    return payload


def run_probe(families, invoke, *, model, profile):
    """Invoke once per family and twice more only when the public trigger fires.

    The injected callable receives a public request and returns a model receipt.
    Keep all generated receipts evaluator-side.
    """
    for row, pair in families:
        if not pair or any(case.observation != pair[0].observation for case in pair):
            raise ValueError("expected siblings sharing one public observation")
        observation = pair[0].observation
        calls = {}

        def generate(name, payload):
            receipt = invoke(payload)
            if receipt["status"] == "infrastructure failure":
                raise RuntimeError("model request failed after transport retries")
            calls[name] = receipt
            return parse(receipt["raw"]) if receipt["status"] == "parsed" else None

        initial = generate("initial", request(observation, model, profile))
        codes = feedback(observation, initial)
        triggered = bool(codes) and observation.writable
        candidates = {"G0": (initial,), "G2": (deterministic(observation),)}
        reviews = (("G1", ("review_proposal",) * len(codes)), ("G3", codes))
        if sha256(row["family_id"].encode()).digest()[0] % 2:
            reviews = reviews[::-1]
        for arm, review in reviews:
            candidates[arm] = (initial,)
            if triggered:
                revised = generate(arm, retry_request(observation, initial, model, profile, review))
                candidates[arm] = (initial, revised)
        results = {}
        for arm, proposals in candidates.items():
            proposal, route = select_candidate(observation, proposals)
            results[arm] = [
                {**asdict(decompose(case, proposals, Decision(proposal, route))), "route": route}
                for case in pair
            ]
        yield {"family_id": row["family_id"], "domain": row["domain"],
               "scenario": row.get("scenario"), "mixture": row.get("arm"),
               "triggered": triggered, "calls": calls, "arms": results}
