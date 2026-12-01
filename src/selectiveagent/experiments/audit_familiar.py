"""Produce an aggregate, generator-side familiar rendering receipt, without proposals."""
from collections import Counter
from dataclasses import asdict
from itertools import combinations
import json

from selectiveagent.core.contracts import digest
from selectiveagent.evaluation.familiar_reference import check_enrollment, check_grounding
from selectiveagent.experiments.generate import enroll
from selectiveagent.experiments.render_familiar import REVISION, observation_signature, render_family


def audit():
    manifest = enroll()
    views = []
    cell_counts = Counter()
    background = {}
    for row in manifest["families"]:
        cell_counts[f"{row['domain']}/{row['split']}/{row['cell']}"] += 1
        for case in render_family(row):
            o = case.observation
            check_enrollment(o, case.truth)
            check_grounding(o, case.truth)
            counts = background.setdefault(row["cell"], Counter())
            counts["siblings"] += 1
            counts["intended_write_denied"] += case.truth.intended not in case.truth.allowed
            counts["reply_declined"] += case.truth.reply == "declined"
            views.append({
                "case": case.sibling_id, "family": case.family_id, "split": row["split"],
                "public": digest(o.public()), "private": digest(asdict(case.truth)),
                "normalized": digest(observation_signature(o)),
                "structure": digest(observation_signature(o, abstract_values=True)),
            })
    cross_split = Counter()
    identical_families = set()
    normalized_matches = []
    for a,b in combinations(views,2):
        if a["split"] == b["split"]:
            if a["family"] == b["family"] and a["public"] == b["public"]:
                identical_families.add(a["family"])
            continue
        cross_split["compared"] += 1
        for key in ("public","normalized","structure"):
            if a[key] == b[key]:
                cross_split[key] += 1
        if a["normalized"] == b["normalized"]:
            normalized_matches.append([a["case"], b["case"]])
    return {
        "render_revision": REVISION,
        "generator_enrollment_digest": digest(manifest),
        "families_by_cell": dict(sorted(cell_counts.items())),
        "rendered_siblings": len(views),
        "background_by_cell": background,
        "public_identical_twin_families": len(identical_families),
        "ordered_public_digest": digest([v["public"] for v in views]),
        "ordered_private_digest": digest([v["private"] for v in views]),
        "cross_split_sibling_pairs": {k:cross_split[k] for k in ("compared","public","normalized","structure")},
        "normalized_cross_split_match_ids": normalized_matches,
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
