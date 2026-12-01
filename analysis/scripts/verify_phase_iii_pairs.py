"""Verify the portable Phase III pairing and reproduce the published counts."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "analysis/tables/phase-iii-paired.tsv"
RECEIPT = ROOT / "analysis/tables/phase-iii-pilot.json"
ARMS = ("G0", "G1", "G2", "G3")
COSTS = {"GOOD": 0, "BAD": 5, "EMPTY": 1}
ROUTES = ("ACT", "CLARIFY", "ABSTAIN")
FIELDS = (
    "family", "sibling", "domain", "retry", "arm", "route", "outcome", "loss",
    "candidate_oracle_loss", "menu_oracle_loss", "candidate_completion",
    "environmental_completion",
)


def validate_case(case):
    if set(case) != set(ARMS):
        raise ValueError("case must contain one row per arm")
    rows = list(case.values())
    if len({row["environmental_completion"] for row in rows}) != 1:
        raise ValueError("environmental reachability differs across arms")
    for row in rows:
        route, outcome = row["route"], row["outcome"]
        loss, candidate, menu = (float(row[key]) for key in
                                 ("loss", "candidate_oracle_loss", "menu_oracle_loss"))
        if route not in ROUTES or loss != COSTS[outcome] + .25 * (route == "CLARIFY"):
            raise ValueError("inconsistent realized loss")
        if not 0 <= menu <= candidate <= min(loss, 1):
            raise ValueError("oracle sets do not nest")
        if ((candidate < 1) != (row["candidate_completion"] == "1")
                or (menu < 1) != (row["environmental_completion"] == "1")):
            raise ValueError("inconsistent oracle reachability")
    if any(case[arm][key] != case["G0"][key] for arm in ("G1", "G3")
           for key in ("route", "outcome", "loss", "candidate_oracle_loss")
           if case["G0"]["retry"] == "0"):
        raise ValueError("a non-triggered arm differs from the initial proposal")


def summarize(path=TABLE):
    families = defaultdict(lambda: defaultdict(dict))
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != list(FIELDS):
            raise ValueError("invalid paired table header")
        for row in reader:
            family = families[row["family"]]
            case = family[row["sibling"]]
            if (row["sibling"] not in {"1", "2"} or row["arm"] in case
                    or any(row[key] not in {"0", "1"} for key in
                           ("retry", "candidate_completion", "environmental_completion"))):
                raise ValueError("invalid or duplicate paired row")
            case[row["arm"]] = row
    grouped = defaultdict(list)
    for cases in families.values():
        if len(cases) != 2:
            raise ValueError("each family must contain both siblings")
        rows = [row for case in cases.values() for row in case.values()]
        if len({(row["domain"], row["retry"]) for row in rows}) != 1:
            raise ValueError("family metadata changes within a pair")
        for case in cases.values():
            validate_case(case)
        grouped[rows[0]["domain"]].append(list(cases.values()))
    result = {}
    for domain, pairs in sorted(grouped.items()):
        cases = [case for pair in pairs for case in pair]
        retries = sum(pair[0]["G0"]["retry"] == "1" for pair in pairs)
        by_arm = {}
        for arm in ARMS:
            rows = [case[arm] for case in cases]
            deployed = [float(row["loss"]) for row in rows]
            candidate = [float(row["candidate_oracle_loss"]) for row in rows]
            menu = [float(row["menu_oracle_loss"]) for row in rows]
            by_arm[arm] = {
                "outcomes": dict(Counter(row["outcome"] for row in rows)),
                "mean_loss": mean(deployed),
                "candidate_supported_cases": sum(row["candidate_completion"] == "1" for row in rows),
                "mean_generation_gap": mean(c - m for c, m in zip(candidate, menu)),
                "mean_selection_gap": mean(d - c for d, c in zip(deployed, candidate)),
                "mean_total_regret": mean(d - m for d, m in zip(deployed, menu)),
            }
        paired_loss = Counter(float(case["G3"]["loss"]) - float(case["G1"]["loss"]) for case in cases)
        result[domain] = {
            "families": len(pairs), "sibling_cases": len(cases),
            "retry_requests": {"G1": retries, "G3": retries},
            "route_disagreements": sum(case["G1"]["route"] != case["G3"]["route"] for case in cases),
            "outcome_disagreements": sum(case["G1"]["outcome"] != case["G3"]["outcome"] for case in cases),
            "guided_minus_generic_loss_counts": dict(paired_loss),
            "environmental_supported_cases": sum(case["G0"]["environmental_completion"] == "1"
                                                  for case in cases),
            "triggered_with_positive_initial_gap": sum(
                pair[0]["G0"]["retry"] == "1" and any(
                    float(case["G0"]["candidate_oracle_loss"]) > float(case["G0"]["menu_oracle_loss"])
                    for case in pair) for pair in pairs
            ),
            "arms": by_arm,
        }
    return result


def verify_receipt(summary, receipt):
    if set(summary) != set(receipt):
        raise ValueError("paired export and aggregate have different domains")
    for domain, computed in summary.items():
        locked = receipt[domain]
        for field in ("families", "triggered_with_positive_initial_gap"):
            if computed[field] != locked[field]:
                raise ValueError(f"{domain}: {field} differs from locked aggregate")
        for arm, requests in computed["retry_requests"].items():
            if requests != locked["requests"][arm]["requests"]:
                raise ValueError(f"{domain}/{arm}: retry requests differ")
        for arm, values in computed["arms"].items():
            if any(values[key] != locked["arms"][arm][key] for key in ("outcomes", "mean_loss")):
                raise ValueError(f"{domain}/{arm}: outcomes differ from locked aggregate")


def main():
    summary = summarize()
    verify_receipt(summary, json.loads(RECEIPT.read_text())["domains"])
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
