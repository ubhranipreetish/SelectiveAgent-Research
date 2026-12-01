"""Descriptive metrics for paired losses and branch predictions."""

from collections import defaultdict
from math import ceil, isclose, isfinite
from random import Random
from statistics import mean

from selectiveagent.core.contracts import digest

OUTCOMES = ("GOOD", "BAD", "EMPTY")


def _quantile(ordered, probability):
    index = (len(ordered) - 1) * probability
    lower = int(index)
    fraction = index - lower
    return ordered[lower] + fraction * (ordered[ceil(index)] - ordered[lower])


def paired_family_contrasts(rows, *, draws=10_000, seed=0):
    """Compute equal-cell S minus B4 estimates for one regime at a time."""
    if draws < 1:
        raise ValueError("bootstrap requires at least one draw")
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    family_locations = {}
    for row in rows:
        domain, cell, family = (row[key] for key in ("domain", "cell", "family_id"))
        if family_locations.setdefault(family, (domain, cell)) != (domain, cell):
            raise ValueError("family crosses domain or cell")
        losses = row["selective_loss"], row["reference_loss"]
        if not all(isfinite(loss) for loss in losses):
            raise ValueError("losses must be finite")
        groups[domain][cell][family].append(losses)

    rng = Random(seed)
    result = {}
    for domain, cells in sorted(groups.items()):
        cell_metrics = {}
        differences = []
        for cell, families in sorted(cells.items()):
            pairs = [tuple(map(mean, zip(*families[family]))) for family in sorted(families)]
            selective, reference = map(mean, zip(*pairs))
            deltas = [left - right for left, right in pairs]
            differences.append(deltas)
            cell_metrics[cell] = dict(families=len(families),
                                      cases=sum(map(len, families.values())),
                                      selective_loss=selective, reference_loss=reference,
                                      delta=mean(deltas))
        interval = None
        if all(len(cell) >= 2 for cell in differences):
            samples = sorted(mean(mean(rng.choices(cell, k=len(cell))) for cell in differences)
                             for _ in range(draws))
            interval = [_quantile(samples, .025), _quantile(samples, .975)]
        result[domain] = dict(cells=cell_metrics,
                              families=sum(cell["families"] for cell in cell_metrics.values()),
                              cases=sum(cell["cases"] for cell in cell_metrics.values()),
                              selective_loss=mean(cell["selective_loss"] for cell in cell_metrics.values()),
                              reference_loss=mean(cell["reference_loss"] for cell in cell_metrics.values()),
                              delta=mean(map(mean, differences)), interval_95=interval)
    return result


def calibration(rows):
    """Score one domain, regime and feasible branch using five fixed bins."""
    buckets = [[] for _ in range(5)]
    scores = []
    for row in rows:
        probabilities, outcome = row["probabilities"], row["outcome"]
        if (set(probabilities) != set(OUTCOMES) or outcome not in OUTCOMES
                or not all(0 <= value <= 1 for value in probabilities.values())
                or not isclose(sum(probabilities.values()), 1, abs_tol=1e-9)):
            raise ValueError("invalid outcome or probability distribution")
        errors = [(probabilities[label] - (label == outcome)) ** 2 for label in OUTCOMES]
        scores.append((sum(errors), errors[0]))
        confidence = probabilities["GOOD"]
        buckets[min(int(confidence * 5), 4)].append((confidence, outcome == "GOOD"))

    bins = []
    for bucket in buckets:
        confidence, observed = map(mean, zip(*bucket)) if bucket else (None, None)
        bins.append(dict(count=len(bucket), mean_confidence=confidence, observed_good=observed))
    n = len(scores)
    multiclass, binary = map(mean, zip(*scores)) if scores else (None, None)
    ece = (sum(b["count"] * abs(b["mean_confidence"] - b["observed_good"])
               for b in bins if b["count"]) / n) if n else None
    return dict(cases=n, multiclass_brier=multiclass, good_brier=binary, ece=ece, bins=bins)


def risk_coverage(rows, *, enrolled, seed=0):
    """Rank feasible proposals by predicted GOOD with deterministic blind ties."""
    rows = list(rows)
    n = len(rows)
    if enrolled < n or len({row["case_id"] for row in rows}) != n:
        raise ValueError("expected at most one feasible proposal per enrolled case")
    if any(not 0 <= row["p_good"] <= 1 or row["outcome"] not in OUTCOMES for row in rows):
        raise ValueError("invalid prediction")
    ranked = sorted(rows, key=lambda row: (-row["p_good"], digest([seed, row["case_id"]])))
    errors = 0
    risks = []
    for prefix, row in enumerate(ranked, start=1):
        errors += row["outcome"] != "GOOD"
        risks.append(errors / prefix)
    return dict(feasible=n, enrolled=enrolled, feasible_fraction=n / enrolled if enrolled else None,
                aurc=mean(risks) if n else None,
                prefix_risk={str(q): risks[ceil(q * n) - 1] if n else None
                             for q in (.25, .5, .75)},
                curve=[dict(coverage=k / n, risk=risk) for k, risk in enumerate(risks, 1)])
