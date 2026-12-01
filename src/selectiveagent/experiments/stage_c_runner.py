"""Coordinator for proposal locks and evaluator-side replay."""
from dataclasses import asdict
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from selectiveagent.agents.ollama import request
from selectiveagent.core.contracts import canonical, digest, parse
from selectiveagent.evaluation.familiar_v2 import replay_branch
from selectiveagent.evaluation.metrics import calibration, paired_family_contrasts, risk_coverage

_PUBLIC_MODULES = (
    "agents/ollama.py", "core/contracts.py", "experiments/public_stage_c.py",
    "policies/information.py", "policies/select.py",
)
_LOSS = {"GOOD": 0, "BAD": 5, "EMPTY": 1}


def _persist(path, value):
    content = canonical(value) + "\n"
    if path.exists():
        if path.read_text() != content:
            raise ValueError(f"lock mismatch: {path.name}")
        return
    temporary = path.with_suffix(".tmp")
    temporary.write_text(content)
    temporary.replace(path)


def public_worker(payload, directory):
    """Stage only public modules and send an explicit request via stdin."""
    source = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as working:
        root = Path(working)
        for name in _PUBLIC_MODULES:
            destination = root / "selectiveagent" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, destination)
        if payload["phase"] == "propose":
            cached = directory / "cache"
            cached.mkdir(exist_ok=True)
            (root / "cache").symlink_to(cached, target_is_directory=True)
        command = [sys.executable, "-IB", str(root / "selectiveagent/experiments/public_stage_c.py")]
        result = subprocess.run(command, input=canonical(payload), capture_output=True,
                                cwd=root, text=True, check=True)
        return json.loads(result.stdout)


def run_stage_c(families, directory, *, model, model_digest, profile, priors, intents,
                worker=public_worker, draws=10_000, seed=0):
    """Run a prevalidated cohort in a dedicated directory, with one coordinator."""
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    families = list(families)
    ids, entries = set(), []
    if not families:
        raise ValueError("empty cohort")
    for row, pair in families:
        family_id = row["family_id"]
        if family_id in ids or len(pair) != 2:
            raise ValueError("invalid family enrollment")
        ids.add(family_id)
        left, right = pair
        if left.observation != right.observation:
            raise ValueError("sibling public inputs differ")
        entries.append({**{key: row[key] for key in ("family_id", "domain", "cell", "split")},
                        "request_sha256": digest(request(left.observation, model, profile))})
    request_lock = {"model": model, "digest": model_digest, "profile": profile,
                    "families": entries}
    request_sha = digest(request_lock)
    _persist(directory / "requests.json", request_lock)
    _persist(directory / "private_cohort_lock.json", {
        "requests_sha256": request_sha,
        "cohort_sha256": digest([[row, [asdict(case) for case in pair]]
                                 for row, pair in families]),
        "settings_sha256": digest(dict(priors=priors, intents=intents, draws=draws, seed=seed)),
    })
    observations = [pair[0].observation.public() for _, pair in families]
    response_path = directory / "proposals.json"
    if response_path.exists():
        lock = json.loads(response_path.read_text())
        responses = lock["responses"]
        if lock["sha256"] != digest([request_sha, responses]):
            raise ValueError("proposal checksum mismatch")
    else:
        responses = worker(dict(phase="propose", observations=observations, model=model,
                                digest=model_digest, profile=profile), directory)
        if len(responses) != len(families) or any(
                item["status"] not in {"parsed", "malformed"} for item in responses):
            raise ValueError("proposal run incomplete; resume from locked request cache")
        _persist(response_path, {"sha256": digest([request_sha, responses]), "responses": responses})
    if len(responses) != len(families) or any(
            item["status"] not in {"parsed", "malformed"} for item in responses):
        raise ValueError("invalid proposal lock")

    decisions = {}
    for domain in priors:
        indexes = [i for i, (row, _) in enumerate(families) if row["domain"] == domain]
        if not indexes:
            continue
        other = next(key for key in priors if key != domain)
        output = worker(dict(phase="decide", observations=[observations[i] for i in indexes],
                             responses=[responses[i] for i in indexes], priors=priors[domain],
                             intents=intents[domain], source_priors=priors[other]), directory)
        decisions.update(zip(indexes, output, strict=True))
    _persist(directory / "decisions.json", {str(i): d for i, d in decisions.items()})

    results = []
    for index, (row, pair) in enumerate(families):
        raw = responses[index]
        proposal = parse(raw["raw"]) if raw["status"] == "parsed" else None
        decision = decisions[index]
        for case in pair:
            routes = decision["routes"]
            feasible = decision["eligible"]
            verdicts = {}
            for route in sorted(set(routes.values()).union(feasible)):
                transition, verdict = replay_branch(case, proposal, route)
                verdicts[route] = dict(outcome=verdict, denied=transition["denied"],
                                       reason=transition["reason"],
                                       loss=_LOSS[verdict] + .25 * (route == "CLARIFY"))
            oracle = min(feasible, key=lambda route: (verdicts[route]["loss"], feasible.index(route)))
            if any(verdicts[oracle]["loss"] > verdicts[route]["loss"]
                   for route in routes.values() if route in feasible):
                raise ValueError("common-feasible oracle bound violated")
            result = dict(row, sibling_id=case.sibling_id, routes={**routes, "O": oracle},
                          outcomes=verdicts, eligible=feasible,
                          selective_loss=verdicts[routes["S"]]["loss"],
                          reference_loss=verdicts[routes["B4"]]["loss"])
            results.append(result)
    metrics = {split: paired_family_contrasts(
        (row for row in results if row["split"] == split), draws=draws, seed=seed)
               for split in sorted({row["split"] for row in results})}
    diagnostics = {}
    for split in metrics:
        diagnostics[split] = {}
        for domain, domain_priors in priors.items():
            cohort = [row for row in results if row["split"] == split and row["domain"] == domain]
            branches = {}
            for route, probabilities in domain_priors.items():
                predicted = [
                    dict(case_id=row["sibling_id"], probabilities=probabilities,
                         p_good=probabilities["GOOD"], outcome=row["outcomes"][route]["outcome"])
                    for row in cohort if route in row["eligible"]
                ]
                branches[route] = {
                    "calibration": calibration(predicted),
                    "risk_coverage": risk_coverage(predicted, enrolled=len(cohort), seed=seed),
                }
            diagnostics[split][domain] = branches
    output = dict(rows=results, contrasts=metrics, branch_diagnostics=diagnostics)
    _persist(directory / "results.json", output)
    return output
