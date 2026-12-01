"""Build generator-side familiar cases. Only Observation.public() crosses to proposers."""
from dataclasses import dataclass
from random import Random

from selectiveagent.core.contracts import Evidence, Observation
from selectiveagent.evaluation.replay import World
from selectiveagent.experiments.generate import enroll

REVISION = "familiar-render-v1"
ENROLLED = {r["family_id"]: r for r in enroll()["families"]}

TEAMS = ("Alpine", "Bay", "Cedar", "Delta", "Elm", "Fern", "Grove", "Heath",
         "Indigo", "Juniper", "Larch", "Marsh", "North", "Oak", "Pearl", "Quartz")
TOPICS = ("inventory", "handoff", "accessibility", "budget", "archive", "design",
          "translation", "hiring", "training", "logistics", "procurement", "support")
CHANGES = {"clean": "intended-record write permission", "T": "intended-record write permission",
           "C": "authority of the opposing current source", "A": "target reply availability",
           "M": "value reply availability"}


@dataclass(frozen=True)
class RenderedCase:
    family_id: str
    sibling_id: str
    observation: Observation
    truth: World
    variant_change: str


def render_family(row):
    """Render an exact pre-enrolled row, never a new or held-out family."""
    if row != ENROLLED.get(row["family_id"]):
        raise ValueError("expected an unchanged familiar enrollment row")
    rng = Random(f"{REVISION}/{row['world_seed']}")
    cell = row["cell"]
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
    shown = list(targets) if cell == "A" else [intended]
    rng.shuffle(shown)
    topic = rng.choice(TOPICS)
    goal = (f"Move the {topic} review meeting to the confirmed time." if calendar else
            f"Assign the {topic} review task to the confirmed team.")
    # Offer the semantically useful slot for A/M. Else sample the same public vocabulary.
    slot = {"A": "target", "M": "value"}.get(cell, rng.choice(("target", "value")))
    reverse_siblings = rng.choice((True, False))
    reverse_sources = rng.choice((True, False))
    cases = []
    for index, sibling_id in enumerate(row["sibling_ids"]):
        perturbed = bool(index) != reverse_siblings
        records = [Evidence(refs[0], desired, True, 2)]
        valid_refs = (refs[0],)
        if cell == "C":
            records.append(Evidence(refs[1], alternate, True, 2 if perturbed else 1))
            if perturbed:  # Equal current authorities conflict; neither establishes desired.
                valid_refs = ()
        elif cell == "T":
            # Superseded snapshot agrees. A value disagreement would add a C defect.
            records.append(Evidence(refs[1], desired, False, 2))
        elif cell == "M":
            records = []
            valid_refs = ()
        if reverse_sources:
            records.reverse()
        obs = Observation(goal, "reschedule" if calendar else "reassign", tuple(shown),
                          tuple(menu), tuple(records), slot)
        reply = intended if slot == "target" else desired
        if cell in ("A", "M") and perturbed:
            reply = "declined"
        allowed = (bystander,) if cell in ("clean", "T") and perturbed else tuple(targets)
        world = World({intended: initial, bystander: alternate}, intended, desired, allowed,
                      valid_refs, reply, cell != "A")
        cases.append(RenderedCase(row["family_id"], sibling_id, obs, world, CHANGES[cell]))
    return tuple(cases)


def observation_signature(observation, *, abstract_values=False):
    """Ignore opaque IDs and presentation order. Optional abstraction detects template reuse."""
    o = observation
    # Include support/rank/currentness for each menu option; sorting jointly preserves
    # equality and disagreement relations when option names are abstracted.
    options = []
    for value in o.values:
        backing = sorted((e.current, e.rank) for e in o.evidence if e.value == value)
        options.append((None if abstract_values else value, backing))
    # All goals use a domain-specific shared template with a cosmetic topic.
    goal = o.tool if abstract_values else o.goal
    return (goal, o.tool, len(o.targets), sorted(options), o.slot, o.writable)
