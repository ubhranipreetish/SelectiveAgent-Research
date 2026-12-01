"""Public-only Stage C worker, executed from an isolated module tree."""
import json
import sys
from pathlib import Path

# Isolated Python ignores PYTHONPATH. Add only this worker's staged source tree.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from selectiveagent.agents.ollama import installed, propose
from selectiveagent.core.contracts import Evidence, Observation, parse
from selectiveagent.policies.information import information_route
from selectiveagent.policies.select import decide, eligible_routes


def main():
    payload = json.load(sys.stdin)
    observations = [Observation(**{**o, "evidence": tuple(Evidence(**e) for e in o["evidence"])})
                    for o in payload["observations"]]
    if payload["phase"] == "propose":
        model, digest = payload["model"], payload["digest"]
        if installed(model)["digest"] != digest:
            raise ValueError("installed model digest differs from lock")
        output = []
        for observation in observations:
            result, _ = propose(observation, model, digest, Path.cwd() / "cache",
                                profile=payload["profile"])
            output.append(result)
            if result["status"] == "infrastructure failure":
                break
    elif payload["phase"] == "decide":
        priors = payload["priors"]
        intent = {(tool, value): count for tool, value, count in payload["intents"]}
        output = []
        for o, raw in zip(observations, payload["responses"], strict=True):
            proposal = parse(raw["raw"]) if raw["status"] == "parsed" else None
            routes = decide(o, proposal, priors)
            routes["V"] = information_route(o, proposal, intent)
            routes["S_no_clarify"] = decide(
                o, None if proposal is None else type(proposal)(
                    proposal.tool, proposal.target, proposal.value, proposal.refs, None),
                priors)["S"]
            collapsed = {branch: {"GOOD": p["GOOD"], "BAD": 1 - p["GOOD"], "EMPTY": 0}
                         for branch, p in priors.items()}
            routes["S_collapsed_failure"] = decide(o, proposal, collapsed)["S"]
            routes["S_source_transfer"] = decide(o, proposal, payload["source_priors"])["S"]
            output.append({"routes": routes, "eligible": eligible_routes(o, proposal)})
    else:
        raise ValueError("unknown worker phase")
    json.dump(output, sys.stdout, allow_nan=False)


if __name__ == "__main__":
    main()
