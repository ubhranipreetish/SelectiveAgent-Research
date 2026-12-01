"""Create an anonymized held-out packet or reconcile independently locked verdicts."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from selectiveagent.agents.ollama import request
from selectiveagent.core.contracts import digest, parse
from selectiveagent.experiments.render_familiar_v2 import _render_family

RUN = Path("runs/stage-c-pilot")
AGGREGATE = Path("experiments/evidence_shift/preliminary-summary.json")
SALT = "m5-held-out-audit-v1"
COUNT = 3


def read(path):
    return json.loads(path.read_bytes())


def write(path, content):
    with path.open("x") as stream:
        json.dump(content, stream, indent=2, sort_keys=True)
        stream.write("\n")


def selected_cases():
    raw = (RUN / "results.json").read_bytes()
    if sha256(raw).hexdigest() != read(AGGREGATE)["result_sha256"]:
        raise ValueError("results do not match committed aggregate")
    request_lock = read(RUN / "requests.json")
    proposal_lock = read(RUN / "proposals.json")
    responses = proposal_lock["responses"]
    if digest([digest(request_lock), responses]) != proposal_lock["sha256"]:
        raise ValueError("proposals do not match locked requests")
    by_stratum = defaultdict(list)
    records = defaultdict(list)
    for row in json.loads(raw)["rows"]:
        records[row["family_id"]].append(row)
    for request_row, response in zip(request_lock["families"], responses, strict=True):
        if request_row["split"] == "sealed_shift":
            by_stratum[request_row["domain"], request_row["cell"]].append((request_row, response))
    if len(by_stratum) != 4 or any(len(rows) != 16 for rows in by_stratum.values()):
        raise ValueError("unexpected shifted enrollment")
    for stratum, rows in sorted(by_stratum.items()):
        ordered = sorted(rows, key=lambda item: digest([SALT, item[0]["family_id"]]))
        for locked, response in ordered[:COUNT]:
            pair = records[locked["family_id"]]
            metadata = {key: pair[0][key] for key in (
                "domain", "split", "cell", "block", "world_seed", "family_id", "sibling_ids")}
            cases = _render_family(metadata)
            by_id = {row["sibling_id"]: row for row in pair}
            if set(by_id) != {case.sibling_id for case in cases}:
                raise ValueError("invalid sibling enrollment")
            fingerprint = digest(request(cases[0].observation, request_lock["model"], request_lock["profile"]))
            if fingerprint != locked["request_sha256"]:
                raise ValueError("reconstructed case differs from locked request")
            proposal = asdict(parse(response["raw"])) if response["status"] == "parsed" else None
            for case in cases:
                row = by_id[case.sibling_id]
                context = asdict(case.truth)
                del context["valid_refs"]
                routes = ["ABSTAIN"] if proposal is None else ["ABSTAIN", "ACT", "CLARIFY"]
                packet = dict(id=digest([SALT, case.sibling_id])[:16],
                              observation=case.observation.public(), context=context,
                              blocked_value=case.blocked_value, proposal=proposal,
                              offered_routes=routes)
                yield stratum, packet, {route: row["outcomes"][route]["outcome"] for route in row["outcomes"]}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("packet", type=Path)
    cli.add_argument("--verdicts", type=Path)
    cli.add_argument("--receipt", type=Path)
    args = cli.parse_args()
    cases = list(selected_cases())
    packet = sorted((row for _, row, _ in cases), key=lambda row: row["id"])
    if args.verdicts is None:
        write(args.packet, packet)
        return
    if args.receipt is None:
        cli.error("--receipt is required with --verdicts")
    if digest(read(args.packet)) != digest(packet):
        raise ValueError("packet differs from deterministic sample")
    verdicts = read(args.verdicts)
    if set(verdicts) != {row["id"] for row in packet}:
        raise ValueError("incomplete review IDs")
    counts = Counter()
    mismatches = Counter()
    sample = Counter()
    for stratum, row, key in cases:
        review = verdicts[row["id"]]
        if set(review) != set(row["offered_routes"]) or any(value not in {"GOOD", "BAD", "EMPTY"} for value in review.values()):
            raise ValueError("invalid review labels")
        sample["/".join(stratum)] += 1
        for route, outcome in key.items():
            counts[route] += 1
            if review[route] != outcome:
                mismatches[route] += 1
    write(args.receipt, {
        "reviewer_type": "independent blinded AI reviewer",
        "selection": "lowest salted SHA-256 family ranks within domain and shifted cell",
        "selection_salt": SALT,
        "families_per_domain_cell": COUNT,
        "siblings_by_domain_cell": dict(sample),
        "routes_reviewed": dict(counts),
        "disagreements_by_route": dict(mismatches),
        "packet_sha256": sha256(args.packet.read_bytes()).hexdigest(),
        "review_verdicts_sha256": sha256(args.verdicts.read_bytes()).hexdigest(),
        "source_result_sha256": read(AGGREGATE)["result_sha256"],
    })


if __name__ == "__main__":
    main()
