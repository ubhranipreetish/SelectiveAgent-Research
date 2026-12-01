"""Summarize a complete E06 probe by domain and protocol family thresholds."""
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def summarize(results):
    domains = {}
    for domain in ("scheduling", "task_management"):
        records = [row for row in results["records"] if row["domain"] == domain]
        dev = [row for row in records if row["split"] == "development"]
        fits = [row for row in records if row["split"] == "fit"]
        methods = ("rule", "nuisance_route")
        losses = {method: sum(row["costs"][row[method]] for row in dev) / len(dev)
                  for method in methods}
        prior_loss = {route: sum(row["costs"].get(route, 1) for row in fits)
                      for route in ("ACT", "CLARIFY", "ABSTAIN")}
        prior = min(prior_loss, key=lambda route: (prior_loss[route], route != "ABSTAIN"))
        losses["fit_prior"] = sum(row["costs"].get(prior, 1) for row in dev) / len(dev)
        losses["private_oracle"] = sum(min(row["costs"].values()) for row in dev) / len(dev)
        support = {}
        for route in ("ACT", "CLARIFY"):
            support[route] = {}
            for split, floor in (("fit", 10), ("calibration", 5), ("development", None)):
                counts = {outcome: results["support"].get(f"{domain}/{split}/{route}/{outcome}", 0)
                          for outcome in ("GOOD", "BAD", "EMPTY")}
                support[route][split] = {"counts": counts, "floor": floor,
                                         "passes": min(counts.values()) >= floor if floor else None}
        domains[domain] = {
            "development_mean_loss": losses, "fit_prior_route": prior,
            "family_statuses": dict(Counter(row["raw"]["status"] for row in
                         {row["family_id"]: row for row in records}.values())),
            "development_rule_routes": dict(Counter(row["rule"] for row in dev)),
            "development_rule_outcomes": dict(Counter(row["labels"][row["rule"]] for row in dev)),
            "branch_support": support,
        }
    return domains


if __name__ == "__main__":
    print(json.dumps(summarize(json.loads((ROOT / "results.json").read_text())),
                     indent=2, sort_keys=True))
