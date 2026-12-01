"""Export aggregate-only analysis from the locked preliminary evaluator run."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import mean, median, quantiles

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "runs/stage-c-pilot"


def read(path):
    return json.loads(path.read_bytes())


def digest(value):
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(payload.encode()).hexdigest()


def rate(num, denom):
    return num / denom if denom else None


def summaries(rows):
    groups = defaultdict(list)
    for row in rows:
        for cell in ("all", row["cell"]):
            groups[row["split"], row["domain"], cell].append(row)
    output = {}
    for cohort, cases in sorted(groups.items()):
        methods = {}
        for method in sorted(cases[0]["routes"]):
            chosen = [(row, row["routes"][method]) for row in cases]
            judgments = [row["outcomes"][route] for row, route in chosen]
            routes = Counter(route for _, route in chosen)
            outcomes = Counter(j["outcome"] for j in judgments)
            failures = Counter(j["reason"] for j in judgments if j["outcome"] != "GOOD")
            count = len(cases)
            attempts = count - routes["ABSTAIN"]
            denied = sum(j["denied"] for j in judgments)
            asked = [(row, row["outcomes"][route]) for row, route in chosen if route == "CLARIFY"]
            premature = sum(
                min(row["outcomes"][option]["loss"] for option in row["eligible"]) < 1
                for row, route in chosen if route == "ABSTAIN")
            gain = [
                min(row["outcomes"][option]["loss"] for option in row["eligible"]
                    if option != "CLARIFY") - score["loss"]
                for row, score in asked]
            sensitivity = {
                f"bad={bad},ask={ask}": mean(
                    {"GOOD": 0, "BAD": bad, "EMPTY": 1}[score["outcome"]]
                    + ask * (route == "CLARIFY")
                    for (_, route), score in zip(chosen, judgments))
                for bad, ask in product((2, 5, 10), (.1, .25, .5))}
            methods[method] = {
                "cases": count, "families": len({row["family_id"] for row in cases}),
                "routes": dict(routes), "outcomes": dict(outcomes),
                "failures": dict(failures), "mean_loss": mean(j["loss"] for j in judgments),
                "completion_rate": rate(outcomes["GOOD"], count),
                "immediate_coverage": rate(routes["ACT"], count),
                "harm_rate": rate(outcomes["BAD"], count),
                "harm_per_attempt": rate(outcomes["BAD"], attempts),
                "denied_attempts": denied, "denied_rate": rate(denied, count),
                "denied_per_attempt": rate(denied, attempts),
                "premature_abstentions": premature,
                "premature_abstention_rate": rate(premature, routes["ABSTAIN"]),
                "clarification_yield": rate(sum(j["outcome"] == "GOOD" for _, j in asked), len(asked)),
                "unavailable_reply_rate": rate(sum(j["reason"] == "reply unavailable" for _, j in asked), len(asked)),
                "clarification_gain": mean(gain) if gain else None,
                "fixed_route_sensitivity": sensitivity,
            }
        output["/".join(cohort)] = methods
    return output


def between_regimes(rows, draws, seed):
    """Independent within-cell family resampling for differences across regimes."""
    grouped = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in rows:
        grouped[row["domain"], row["split"]][row["cell"]][row["family_id"]].append(
            (row["selective_loss"], row["reference_loss"]))
    rng = Random(seed)
    results = {}
    for domain in sorted({domain for domain, _ in grouped}):
        cells = {}
        for regime in ("sealed_id", "sealed_shift"):
            cells[regime] = [
                [tuple(map(mean, zip(*siblings))) for _, siblings in sorted(families.items())]
                for _, families in sorted(grouped[domain, regime].items())]
        def contrast(resample):
            means = {}
            for regime, regime_cells in cells.items():
                chosen = [rng.choices(cell, k=len(cell)) if resample else cell for cell in regime_cells]
                means[regime] = tuple(mean(mean(family[i] for family in cell) for cell in chosen)
                                      for i in (0, 1))
            s, b = map(lambda i: means["sealed_shift"][i] - means["sealed_id"][i], (0, 1))
            return s, b, s - b
        estimates = contrast(False)
        samples = list(zip(*(contrast(True) for _ in range(draws))))
        results[domain] = {
            key: {"estimate": value, "interval_95": [
                quantiles(draw, n=40, method="inclusive")[i] for i in (0, 38)]}
            for key, value, draw in zip(("S", "B4", "S_minus_B4"), estimates, samples)}
    return results


def main():
    summary = read(ROOT / "experiments/evidence_shift/preliminary-summary.json")
    locked = (RUN / "results.json").read_bytes()
    if sha256(locked).hexdigest() != summary["result_sha256"]:
        raise ValueError("locked evaluator result hash mismatch")
    run = json.loads(locked)
    config = read(ROOT / "configs/stage-c-pilot.json")
    intervals = config["confidence_interval"]
    proposals = read(RUN / "proposals.json")
    raw = proposals["responses"]
    if proposals["sha256"] != digest([digest(read(RUN / "requests.json")), raw]):
        raise ValueError("locked proposals do not match the request receipt")
    durations = [r["seconds"] for r in raw]
    output = {
        "result_sha256": summary["result_sha256"],
        "contrasts": run["contrasts"],
        "shift_minus_id": between_regimes(run["rows"], intervals["draws"], intervals["seed"]),
        "branch_diagnostics": run["branch_diagnostics"],
        "policy_metrics": summaries(run["rows"]),
        "resources": {
            "requests": len(raw), "calls": sum(r["calls"] for r in raw),
            "retries": sum(r["calls"] - 1 for r in raw),
            "input_tokens": sum(r["input_tokens"] for r in raw),
            "output_tokens": sum(r["output_tokens"] for r in raw),
            "median_seconds": median(durations),
            "p95_seconds": quantiles(durations, n=20, method="inclusive")[-1],
            "peak_memory_bytes": None, "selector_overhead_seconds": None,
        },
        "interpretation": "Descriptive within-template pilot. Fit priors use T=1 with sparse support.",
    }
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
