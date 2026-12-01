"""Evaluator-side release checks for the Stage C pilot."""
from hashlib import sha256
from hmac import compare_digest
import json
import re
from pathlib import Path
from runpy import run_path

IMPLEMENTATION_PATHS = (
    "experiments/m3-preliminary/replay.py",
    "src/selectiveagent/agents/ollama.py",
    "src/selectiveagent/evaluation/familiar_reference.py",
    "src/selectiveagent/evaluation/familiar_v2.py",
    "src/selectiveagent/evaluation/replay.py",
    "src/selectiveagent/experiments/generate.py",
    "src/selectiveagent/experiments/public_stage_c.py",
    "src/selectiveagent/experiments/render_familiar.py",
    "src/selectiveagent/experiments/render_familiar_v2.py",
    "src/selectiveagent/experiments/render_familiar_v2_1.py",
    "src/selectiveagent/experiments/render_stage_c.py",
    "src/selectiveagent/experiments/stage_c_release.py",
    "src/selectiveagent/experiments/stage_c_runner.py",
)


def file_digest(path):
    return sha256(path.read_bytes()).hexdigest()


def implementation_hashes(root):
    return {name: file_digest(root / name) for name in IMPLEMENTATION_PATHS}


def seed_commitment(seed):
    """Commit to a privately stored 256-bit seed encoded as lower-case hex."""
    if not isinstance(seed, str) or not re.fullmatch("[0-9a-f]{64}", seed):
        raise ValueError("expected a 256-bit hexadecimal private seed")
    return sha256(b"selectiveagent-stage-c-seed-v1\0" + bytes.fromhex(seed)).hexdigest()


def verify_release(root, receipt, seed):
    """Validate commitments without rendering worlds or disclosing the seed."""
    protocol = (root / "configs/stage-c-pilot.json").read_bytes()
    if receipt["protocol_sha256"] != sha256(protocol).hexdigest():
        raise ValueError("protocol hash mismatch")
    config = json.loads(protocol)
    for name, expected in config["sha256"].items():
        if file_digest(root / name) != expected:
            raise ValueError(f"frozen dependency mismatch: {name}")
    if receipt["implementation_sha256"] != implementation_hashes(root):
        raise ValueError("implementation hash mismatch")
    if not compare_digest(seed_commitment(seed), receipt["root_seed_commitment"]):
        raise ValueError("private seed commitment mismatch")
    return config

def run_released_stage_c(root, receipt, seed, directory, *, worker=None):
    """Verify the approved release and frozen fit inputs before rendering."""
    from collections import defaultdict

    from selectiveagent.experiments.render_stage_c import _render_cohort
    from selectiveagent.experiments.render_familiar_v2_1 import enrollment, render_family
    from selectiveagent.experiments.stage_c_runner import run_stage_c
    from selectiveagent.policies.information import fit_intents
    from selectiveagent.policies.select import fit_priors

    root = Path(root).resolve()
    if root != Path(__file__).resolve().parents[3]:
        raise ValueError("release root differs from implementation root")
    config = verify_release(root, receipt, seed)
    if config.get("execution_status") != "sealed_release_authorized":
        raise ValueError("sealed release is not authorized")
    fit_reader = run_path(str(root / "experiments/m3-preliminary/replay.py"))
    fits = [case for case in fit_reader["cohort"]() if case[0]["split"] == "fit"]
    priors = fit_priors(fits)
    frozen = json.loads((root / "experiments/m3-preliminary/results.json").read_text())
    if priors != frozen["branch_priors"] or frozen["temperature"] != 1:
        raise ValueError("fit priors differ from frozen policy")
    fit_ids = {row["family_id"] for row, _, _ in fits}
    examples = defaultdict(list)
    for family in enrollment():
        if family["family_id"] in fit_ids:
            case = render_family(family)[0]
            examples[family["domain"]].append(
                (case.observation, case.truth.intended, case.truth.desired))
    intents = {
        domain: [[tool, value, count] for (tool, value), count in sorted(fit_intents(rows).items())]
        for domain, rows in examples.items()
    }
    lock = json.loads((root / "experiments/m2-expansion/lock.json").read_text())
    profile = json.loads((root / "experiments/m2-expansion/profile.json").read_text())
    if lock["profile"] != profile:
        raise ValueError("profile differs from locked familiar requests")
    interval = config["confidence_interval"]
    return run_stage_c(_render_cohort(config, seed), directory, model=lock["model"],
                       model_digest=lock["digest"], profile=profile, priors=priors,
                       intents=intents, draws=interval["draws"], seed=interval["seed"],
                       **({"worker": worker} if worker is not None else {}))
