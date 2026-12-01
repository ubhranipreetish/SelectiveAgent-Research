"""Verify release commitments without preparing any evaluation worlds."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from selectiveagent.experiments.stage_c_release import (
    IMPLEMENTATION_PATHS, file_digest, implementation_hashes, seed_commitment, verify_release,
)


class StageCReleaseTests(unittest.TestCase):
    def test_drift_and_seed_mismatch_fail_before_release(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in IMPLEMENTATION_PATHS:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fabricated implementation")
            dependency = root / "familiar.lock"
            dependency.write_text("fabricated dependency")
            protocol = root / "configs/stage-c-pilot.json"
            protocol.parent.mkdir()
            protocol.write_text(json.dumps({"sha256": {"familiar.lock": file_digest(dependency)}}))
            seed = "ab" * 32
            receipt = {
                "protocol_sha256": file_digest(protocol),
                "implementation_sha256": implementation_hashes(root),
                "root_seed_commitment": seed_commitment(seed),
            }
            self.assertEqual(verify_release(root, receipt, seed), json.loads(protocol.read_text()))
            with self.assertRaisesRegex(ValueError, "commitment mismatch"):
                verify_release(root, receipt, "ac" * 32)
            with self.assertRaisesRegex(ValueError, "implementation hash mismatch"):
                verify_release(root, {**receipt, "implementation_sha256": {}}, seed)
            dependency.write_text("tampered dependency")
            with self.assertRaisesRegex(ValueError, "frozen dependency mismatch"):
                verify_release(root, receipt, seed)
            protocol.write_text("{}")
            with self.assertRaisesRegex(ValueError, "protocol hash mismatch"):
                verify_release(root, receipt, seed)
