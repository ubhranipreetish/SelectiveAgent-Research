"""Run or replay the locked disposable repair probe."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from selectiveagent.agents.ollama import installed, local_api, propose
from selectiveagent.core.contracts import canonical, digest
from selectiveagent.experiments.repair_pilot import cohort, structural_summary
from selectiveagent.experiments.repair_runner import run_probe


def persist(path, value):
    data = canonical(value)
    if path.exists():
        if path.read_text() != data:
            raise ValueError(f"locked artifact differs: {path.name}")
    else:
        with path.open("x") as stream:
            stream.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "live", "offline"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    directory = args.directory
    directory.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[3]
    lock = json.loads((root / "experiments/m2-expansion/lock.json").read_text())
    model, model_digest, profile = (lock[key] for key in ("model", "digest", "profile"))
    families = list(cohort())
    paths = sorted((root / "src/selectiveagent").rglob("*.py"))
    persist(directory / "lock.json", {
        "model": model, "digest": model_digest, "profile": profile,
        "cohort_sha256": digest([(row, pair[0].observation.public()) for row, pair in families]),
        "sources": {str(path.relative_to(root)): sha256(path.read_bytes()).hexdigest() for path in paths},
        "structural": structural_summary(families),
    })
    if args.mode == "prepare":
        return
    if args.mode == "live" and installed(model)["digest"] != model_digest:
        raise ValueError("installed model digest differs from lock")

    def invoke(payload):
        # The existing proposer handles retries and receipt validation. The
        # request digest namespaces the cache, including diagnostic content.
        folder = directory / "cache" / digest([model_digest, payload])
        if args.mode == "offline" and not any(folder.glob("*.json")):
            raise ValueError("missing locked response")
        def dispatch(method, endpoint, _):
            if args.mode == "offline":
                raise ValueError("offline mode forbids model calls")
            return local_api(method, endpoint, payload)
        receipt, _ = propose(families[0][1][0].observation, model, model_digest,
                             folder, call=dispatch, profile=profile)
        return receipt

    persist(directory / "results.json", list(run_probe(families, invoke, model=model, profile=profile)))


if __name__ == "__main__":
    main()
