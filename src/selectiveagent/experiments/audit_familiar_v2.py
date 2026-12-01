"""Aggregate the familiar-only rendering and background design."""

from collections import Counter, defaultdict
from dataclasses import asdict
import json

from selectiveagent.core.contracts import digest
from selectiveagent.evaluation.familiar_reference import check_enrollment, check_grounding
from selectiveagent.experiments.render_familiar_v2 import enrollment, observation_signature, render_family


def audit():
    strata = defaultdict(Counter)
    views = defaultdict(set)
    hashes = []
    for row in enrollment():
        counts = strata["/".join(row[key] for key in ("domain", "split", "cell"))]
        for case in render_family(row):
            observation, truth = case.observation, case.truth
            check_enrollment(observation, truth)
            check_grounding(observation, truth)
            counts["cases"] += 1
            counts["denied"] += truth.intended not in truth.allowed
            counts["declined"] += truth.reply == "declined"
            counts["precondition_blocked"] += case.blocked_value is not None
            counts["target_slot"] += observation.slot == "target"
            counts["evidence_items"] += len(observation.evidence)
            hashes.append(digest(asdict(case)))
            signature = digest(observation_signature(observation))
            views[signature].add(row["split"])
    return {
        "strata": dict(strata),
        "case_digest": digest(hashes),
        "cross_split_normalized_signatures": sum(len(splits) > 1 for splits in views.values()),
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
