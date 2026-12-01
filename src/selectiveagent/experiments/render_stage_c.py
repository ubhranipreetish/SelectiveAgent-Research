"""Evaluator-side Stage C enrollment and duplicate checks."""
from hashlib import sha256
from itertools import product
from random import Random

from selectiveagent.core.contracts import Evidence
from selectiveagent.environments.scheduling.adapter import Adapter as Calendar
from selectiveagent.environments.task_management.adapter import Adapter as Records
from selectiveagent.evaluation.familiar_reference import check_enrollment, check_grounding
from selectiveagent.experiments.generate import DOMAINS, FAMILIAR, derive
from selectiveagent.experiments.render_familiar import observation_signature
from selectiveagent.experiments.render_familiar_v2 import _render_family
from selectiveagent.experiments.render_familiar_v2_1 import enrollment, render_family

FIXTURE_SEED = "public-stage-c-dry-run-fixture"
REVISION = "stage-c-pilot-v1"
CELLS = {"sealed_id": tuple(FAMILIAR), "sealed_shift": ("C+T", "A+M")}


def _observed_defects(observation):
    defects = set()
    current = [item for item in observation.evidence if item.current]
    if len({item.value for item in current}) > 1:
        defects.add("C")
    if any(not item.current for item in observation.evidence):
        defects.add("T")
    if len(observation.targets) > 1:
        defects.add("A")
    if not current:
        defects.add("M")
    return defects


def reserved_m1():
    """Fingerprint all M1 quarantined fixture views, including the CT authority variant."""
    ids = {"alpha", "beta", "latest", "rumor", "old", "value"}
    signatures = set()
    for adapter, domain, desired, decoy, ambiguous_value in (
        (Calendar(), "scheduling", "11:00 UTC", "10:00 UTC", "11:00 UTC"),
        (Records(), "records", "Team Amber", "Team Pine", "Team Pine"),
    ):
        ids.update((f"quarantine-{domain}-CT", f"quarantine-{domain}-AM"))
        for rank in (1, 3):
            notes = (Evidence("latest", desired, True, 3), Evidence("rumor", decoy, True, rank),
                     Evidence("old", decoy, False, 3))
            signatures.add(str(observation_signature(adapter.observe(("alpha",), notes, None))))
        notes = (Evidence("value", ambiguous_value, True, 2),)
        signatures.add(str(observation_signature(adapter.observe(("alpha", "beta"), notes, "target"))))
    return signatures, ids


def render_cohort(config, root_seed, commitment, *, reserved_signatures=(), reserved_ids=()):
    """Build a complete cohort after checking its evaluator-side seed commitment.

    M1 fixture exclusions are mandatory. Optional arguments add exclusions.
    """
    if root_seed != FIXTURE_SEED:
        raise ValueError("only the public dry-run fixture seed is enabled")
    if sha256(root_seed.encode()).hexdigest() != commitment:
        raise ValueError("root seed does not match commitment")
    return _render_cohort(config, root_seed, reserved_signatures, reserved_ids)


def _render_cohort(config, root_seed, reserved_signatures=(), reserved_ids=()):
    counts = config["families_per_domain_per_cell"]
    revision = config.get("generator_revision", REVISION)
    if revision not in (REVISION, "stage-c-pilot-v2"):
        raise ValueError("unknown Stage C generator revision")
    masks = (0, 11, 13, 6) if revision == REVISION else range(16)
    per_cell = len(masks)
    if (set(counts) != set(CELLS) or tuple(config["domains"]) != tuple(DOMAINS)
            or config["siblings_per_family"] != 2
            or any(counts[split] != dict.fromkeys(cells, per_cell) for split, cells in CELLS.items())
            or config["maximum_families"] != len(DOMAINS) * sum(map(len, CELLS.values())) * per_cell):
        raise ValueError("Stage C enrollment differs from frozen pilot")

    signatures, seen = reserved_m1()
    signatures.update(reserved_signatures)
    seen.update(reserved_ids)
    for row in enrollment():
        first, _ = render_family(row)
        signatures.add(str(observation_signature(first.observation)))
        seen.update((row["family_id"], *row["sibling_ids"], *first.truth.initial))
        seen.update(item.ref for item in first.observation.evidence)

    cohort = []
    for domain, split in product(DOMAINS, CELLS):
        for cell in CELLS[split]:
            # V2 crosses all four allocation bits. V1 is retained for historical dry runs.
            phase = Random(derive(revision, root_seed, domain, split, cell)).randrange(16)
            for index, mask in enumerate(masks):
                for attempt in range(128):
                    seed = derive(revision, root_seed, domain, split, cell, index, attempt)
                    row = dict(domain=domain, split=split, cell=cell, block=phase ^ mask,
                               world_seed=seed, family_id=derive(revision, seed),
                               sibling_ids=[derive(revision, seed, i) for i in range(2)])
                    siblings = _render_family(row)
                    first, second = siblings
                    observation = first.observation
                    key = str(observation_signature(observation))
                    ids = {row["family_id"], *row["sibling_ids"], *first.truth.initial,
                           *(item.ref for item in observation.evidence)}
                    if key in signatures or ids & seen:
                        continue
                    expected = set() if cell == "clean" else set(cell.split("+"))
                    if observation != second.observation or _observed_defects(observation) != expected:
                        raise ValueError("unexpected Stage C defect structure")
                    for case in siblings:
                        check_enrollment(case.observation, case.truth)
                        check_grounding(case.observation, case.truth)
                    signatures.add(key)
                    seen.update(ids)
                    cohort.append((row, siblings))
                    break
                else:
                    raise ValueError("Stage C duplicate retries exhausted")
    return cohort
