"""Version v2.1 of familiar enrollment, replacing one colliding family."""
from selectiveagent.experiments.render_familiar_v2 import (
    _render_family, derive, enrollment as previous_enrollment, observation_signature,
)


def enrollment():
    for row in previous_enrollment():
        if (row["domain"], row["split"], row["cell"], row["block"]) == (
                "task_management", "development", "C", 5):
            seed = derive("familiar-v2.1-replacement", row["world_seed"])
            row = dict(row, world_seed=seed,
                       family_id=derive("familiar-v2.1-replacement", seed),
                       sibling_ids=[derive("familiar-v2.1-replacement", seed, i) for i in range(2)])
        yield row


ENROLLED = {row["family_id"]: row for row in enrollment()}


def render_family(row):
    if ENROLLED.get(row["family_id"]) != row:
        raise ValueError("expected an unchanged v2.1 enrollment row")
    return _render_family(row)
