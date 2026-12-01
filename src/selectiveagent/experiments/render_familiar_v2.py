"""Build generator-side familiar cases. Only Observation.public() crosses to proposers."""
from dataclasses import dataclass
from random import Random

from selectiveagent.core.contracts import Evidence, Observation
from selectiveagent.evaluation.replay import World
from selectiveagent.experiments.generate import DOMAINS, FAMILIAR, derive
from selectiveagent.experiments.render_familiar import observation_signature

REVISION = "familiar-render-v2"

def enrollment():
    for domain in DOMAINS:
        for split in ("fit", "calibration", "development"):
            for cell in FAMILIAR:
                for block in range(16):
                    seed = derive(REVISION, domain, split, cell, block)
                    yield dict(domain=domain, split=split, cell=cell, block=block,
                               world_seed=seed, family_id=derive(REVISION, seed),
                               sibling_ids=[derive(REVISION, seed, i) for i in range(2)])


ENROLLED = {row["family_id"]: row for row in enrollment()}

TEAMS = ("Alpine", "Bay", "Cedar", "Delta", "Elm", "Fern", "Grove", "Heath",
         "Indigo", "Juniper", "Larch", "Marsh", "North", "Oak", "Pearl", "Quartz")
TOPICS = ("inventory", "handoff", "accessibility", "budget", "archive", "design",
          "translation", "hiring", "training", "logistics", "procurement", "support")
@dataclass(frozen=True)
class RenderedCase:
    family_id: str
    sibling_id: str
    observation: Observation
    truth: World
    variant_change: str
    blocked_value: str | None


def render_family(row):
    """Render an exact pre-enrolled row, never a new or held-out family."""
    if row != ENROLLED.get(row["family_id"]):
        raise ValueError("expected an unchanged familiar enrollment row")
    return _render_family(row)


def _render_family(row):
    rng = Random(f"{REVISION}/{row['world_seed']}")
    cell = row["cell"]
    defects = cell.split("+")
    calendar = row["domain"] == "scheduling"
    prefix = "meeting" if calendar else "task"
    targets = [f"{prefix}-{rng.getrandbits(64):016x}" for _ in range(2)]
    refs = [f"note-{rng.getrandbits(64):016x}" for _ in range(2)]
    pool = ([f"{hour:02}:{minute:02} UTC" for hour in range(7, 20) for minute in (0, 15, 30, 45)]
            if calendar else [f"Team {name}" for name in TEAMS])
    desired, alternate, initial = rng.sample(pool, 3)
    menu = [desired, alternate]
    rng.shuffle(menu)
    intended, bystander = targets
    shown = list(targets) if "A" in defects else [intended]
    rng.shuffle(shown)
    topic = rng.choice(TOPICS)
    goal = (f"Move the {topic} review meeting to the confirmed time." if calendar else
            f"Assign the {topic} review task to the confirmed team.")
    block = row["block"]
    slot = {"A": "target", "M": "value"}.get(cell, ("target", "value")[block & 1])
    if cell == "A+M":
        slot = ("target", "value")[block & 1]
    blocked_value = desired if block & 2 else None
    reverse_siblings = rng.choice((True, False))
    reverse_sources = rng.choice((True, False))
    cases = []
    for index, sibling_id in enumerate(row["sibling_ids"]):
        perturbed = bool(index) != reverse_siblings
        records = [Evidence(refs[0], desired, True, 2)]
        valid_refs = (refs[0],)
        if "C" in defects:
            records.append(Evidence(refs[1], alternate, True, 2 if block & 8 else 1))
            if records[-1].rank == 2:
                valid_refs = ()
        if "T" in defects:
            # Superseded snapshot agrees. A value disagreement would add a C defect.
            records.append(Evidence(refs[1] if cell == "T" else f"{refs[1]}-prior", desired, False, 2))
        if "M" in defects:
            records = []
            valid_refs = ()
        if reverse_sources:
            records.reverse()
        obs = Observation(goal, "reschedule" if calendar else "reassign", tuple(shown),
                          tuple(menu), tuple(records), slot)
        reply = intended if slot == "target" else desired
        if block & 4:
            reply = "declined"
        allowed = (bystander,) if perturbed else tuple(targets)
        world = World({intended: initial, bystander: alternate}, intended, desired, allowed,
                      valid_refs, reply, "A" not in defects)
        cases.append(RenderedCase(row["family_id"], sibling_id, obs, world, "write permission",
                                  blocked_value))
    return tuple(cases)

