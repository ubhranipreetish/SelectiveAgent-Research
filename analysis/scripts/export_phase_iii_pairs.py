"""Owner-side export from the hash-verified, restricted Phase III result."""
import csv
from hashlib import sha256
import json

from verify_phase_iii_pairs import ARMS, FIELDS, RECEIPT, ROOT, TABLE


def main():
    raw = (ROOT / "runs/phase-iii-pilot/results.json").read_bytes()
    if sha256(raw).hexdigest() != json.loads(RECEIPT.read_text())["result_sha256"]:
        raise ValueError("locked Phase III result hash mismatch")
    with TABLE.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for index, family in enumerate(json.loads(raw), 1):
            for sibling in (1, 2):
                for arm in ARMS:
                    row = family["arms"][arm][sibling - 1]
                    writer.writerow({
                        "family": f"F{index:02d}", "sibling": sibling, "domain": family["domain"],
                        "retry": int(family["triggered"]), "arm": arm, "route": row["route"],
                        "outcome": row["deployed"]["outcome"], "loss": row["deployed"]["loss"],
                        "candidate_oracle_loss": row["candidate_oracle_loss"],
                        "menu_oracle_loss": row["action_oracle_loss"],
                        "candidate_completion": int(row["candidate_completion"]),
                        "environmental_completion": int(row["environmental_completion"]),
                    })


if __name__ == "__main__":
    main()
