"""Exercise the actual proposer serialization without making a model call."""
import json
import unittest

from selectiveagent.agents.ollama import INSTRUCTION, request
from selectiveagent.experiments.generate import enroll
from selectiveagent.experiments.render_familiar import render_family


class PublicPromptTests(unittest.TestCase):
    def test_enrollment_metadata_stays_out_of_every_model_request(self):
        allowed = {"goal", "tool", "targets", "values", "evidence", "slot", "writable"}
        for row in enroll()["families"]:
            with self.subTest(family=row["family_id"]):
                for case in render_family(row):
                    prompt = request(case.observation, "offline-test")["prompt"]
                    self.assertTrue(prompt.startswith(INSTRUCTION))
                    fields = json.loads(prompt[len(INSTRUCTION):])
                    self.assertEqual(set(fields), allowed)
                    for item in fields["evidence"]:
                        self.assertEqual(set(item), {"ref", "value", "current", "rank"})
                    for token in (row["world_seed"], row["family_id"], *row["sibling_ids"]):
                        self.assertNotIn(token, prompt)
