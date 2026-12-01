"""Allocate familiar Stage B families before rendering. Output is generator-side only."""
import hashlib
import json

DOMAINS = ("scheduling", "task_management")
FAMILIAR = ("clean", "C", "T", "A", "M")
STARTER = (("fit", 12), ("calibration", 6), ("development", 6))
REVISION = "stage-b-enrollment-v1"


def derive(*parts):
    """Domain-separate seed streams using a stable, unambiguous encoding."""
    key = json.dumps([REVISION, *parts], separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(key).hexdigest()


def enroll():
    families = []
    for domain in DOMAINS:
        for split, count in STARTER:
            for index in range(count):
                block, position = divmod(index, len(FAMILIAR))
                # Order within a block is seeded without looking at any outcomes.
                cells = sorted(FAMILIAR, key=lambda cell: derive("cell", domain, split, block, cell))
                world_seed = derive("world", domain, split, index)
                family = derive("family", world_seed)
                families.append({
                    "domain": domain, "split": split, "cell": cells[position],
                    "world_seed": world_seed, "family_id": family,
                    "sibling_ids": [derive("sibling", family, k) for k in (0, 1)],
                })
    return {
        "revision": REVISION,
        "purpose": "Generator-side allocation only. No observations, private worlds, or labels rendered.",
        "allocation": "SHA-256 indexed streams; deterministic permuted blocks of five familiar cells.",
        "families": families,
    }


if __name__ == "__main__":
    print(json.dumps(enroll(), indent=2))
