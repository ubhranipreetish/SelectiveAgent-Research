"""Lock ordering and offline process isolation on fabricated families."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from selectiveagent.experiments.render_stage_c import FIXTURE_SEED, render_cohort
from selectiveagent.experiments.stage_c_runner import public_worker, run_stage_c


class StageCRunnerTests(unittest.TestCase):
    config_path = "configs/stage-c-pilot-v1.json"
    family_count = 56

    @classmethod
    def setUpClass(cls):
        config = json.loads(Path(cls.config_path).read_text())
        cls.families = render_cohort(config, FIXTURE_SEED, sha256(FIXTURE_SEED.encode()).hexdigest())
        prior = {branch: dict(GOOD=.25, BAD=.25, EMPTY=.5) for branch in ("ACT", "CLARIFY")}
        cls.settings = dict(model="fixture", model_digest="fixture",
                            profile=None, priors=dict.fromkeys(config["domains"], prior),
                            intents={domain: [] for domain in config["domains"]}, draws=10)

    def fixture_worker(self, payload, directory):
        if payload["phase"] == "decide":
            self.assertTrue((directory / "proposals.json").is_file())
            return public_worker(payload, directory)
        self.assertTrue((directory / "requests.json").is_file())
        self.assertFalse((directory / "decisions.json").exists())
        self.assertEqual(len(payload["observations"]), self.family_count)
        allowed = {"goal", "tool", "targets", "values", "evidence", "slot", "writable"}
        self.assertTrue(all(set(o) == allowed for o in payload["observations"]))
        return [dict(status="malformed", raw="bad proposal") for _ in payload["observations"]]

    def test_lock_then_decide_in_public_process_and_resume(self):
        with TemporaryDirectory() as directory:
            output = run_stage_c(self.families, directory, worker=self.fixture_worker, **self.settings)
            self.assertEqual(len(output["rows"]), self.family_count * 2)
            self.assertTrue(all(row["outcomes"]["ABSTAIN"]["outcome"] == "EMPTY"
                                for row in output["rows"]))
            self.assertEqual(output, run_stage_c(self.families, directory,
                                                 worker=self.fixture_worker, **self.settings))
            family, pair = self.families[0]
            truth = replace(pair[0].truth, allowed=() if pair[0].truth.allowed else (pair[0].truth.intended,))
            altered = [(family, (replace(pair[0], truth=truth), pair[1])), *self.families[1:]]
            with self.assertRaisesRegex(ValueError, "private_cohort_lock"):
                run_stage_c(altered, directory, worker=self.fixture_worker, **self.settings)

    def test_parsed_proposals_are_dispatched_after_lock(self):
        def worker(payload, directory):
            if payload["phase"] == "decide":
                return public_worker(payload, directory)
            return [dict(status="parsed", raw=json.dumps(dict(
                tool=o["tool"], target=o["targets"][0], value=o["values"][0],
                refs=[e["ref"] for e in o["evidence"]], question=o["slot"])))
                    for o in payload["observations"]]

        with TemporaryDirectory() as directory:
            rows = run_stage_c(self.families, directory, worker=worker, **self.settings)["rows"]
            self.assertTrue(all(row["routes"]["B1"] == "ACT" for row in rows))
            self.assertTrue(any(row["outcomes"]["ACT"]["denied"] for row in rows))
            self.assertTrue(any(row["outcomes"]["ACT"]["outcome"] == "GOOD" for row in rows))

    def test_request_bound_proposal_hash_rejects_transplant(self):
        with TemporaryDirectory() as source, TemporaryDirectory() as destination:
            run_stage_c(self.families, source, worker=self.fixture_worker, **self.settings)
            (Path(destination) / "proposals.json").write_bytes(
                (Path(source) / "proposals.json").read_bytes())
            settings = dict(self.settings, model_digest="different")
            with self.assertRaisesRegex(ValueError, "proposal checksum"):
                run_stage_c(self.families, destination, worker=self.fixture_worker, **settings)

    def test_partial_proposal_set_prevents_scoring(self):
        with TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "incomplete"):
                run_stage_c(self.families, directory, worker=lambda *_: [], **self.settings)
            self.assertFalse((Path(directory) / "proposals.json").exists())
            self.assertFalse((Path(directory) / "results.json").exists())


class AmendedStageCRunnerTests(StageCRunnerTests):
    config_path = "configs/stage-c-pilot.json"
    family_count = 224

    def test_fabricated_worker_receives_only_public_inputs(self):
        phases = []

        def worker(payload, directory):
            phases.append(payload["phase"])
            if payload["phase"] == "propose":
                expected = {"phase", "observations", "model", "digest", "profile"}
            else:
                expected = {"phase", "observations", "responses", "priors", "intents",
                            "source_priors"}
            self.assertEqual(set(payload), expected)
            allowed = {"goal", "tool", "targets", "values", "evidence", "slot", "writable"}
            self.assertTrue(all(set(o) == allowed for o in payload["observations"]))
            return self.fixture_worker(payload, directory)

        with TemporaryDirectory() as directory:
            run_stage_c(self.families, directory, worker=worker, **self.settings)
            self.assertEqual(phases, ["propose", "decide", "decide"])
