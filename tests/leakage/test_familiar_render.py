from dataclasses import asdict, replace
import unittest
import json
from pathlib import Path

from selectiveagent.experiments.audit_familiar import audit

from selectiveagent.core.contracts import canonical
from selectiveagent.experiments.generate import enroll
from selectiveagent.experiments.render_familiar import observation_signature, render_family


class FamiliarRenderTests(unittest.TestCase):
    def setUp(self):
        self.rows = enroll()["families"]

    def test_audit_matches_stored_receipt(self):
        path = Path(__file__).resolve().parents[2] / "data/manifests/familiar-render-v1-audit.json"
        self.assertEqual(audit(), json.loads(path.read_text()))

    def test_replay_and_lineage(self):
        owners = {}
        for row in self.rows:
            first = render_family(row)
            self.assertEqual(first, render_family(row))
            self.assertEqual([case.sibling_id for case in first], row["sibling_ids"])
            for case in first:
                self.assertEqual(case.family_id, row["family_id"])
                for record in [*case.truth.initial, *(e.ref for e in case.observation.evidence)]:
                    self.assertEqual(owners.setdefault(record, case.family_id), case.family_id)
                self.assertNotEqual(case.truth.initial[case.truth.intended], case.truth.desired)

    def test_defects_in_rendered_evidence(self):
        for row in self.rows:
            for case in render_family(row):
                o = case.observation
                detected = set()
                if len({e.value for e in o.evidence}) > 1:
                    detected.add("C")
                if any(not e.current for e in o.evidence):
                    detected.add("T")
                if len(o.targets) > 1:
                    detected.add("A")
                if not o.evidence:
                    detected.add("M")
                self.assertEqual(detected, set() if row["cell"] == "clean" else {row["cell"]})

    def test_private_twins_and_public_boundary(self):
        for row in self.rows:
            a,b = render_family(row)
            self.assertEqual(set(a.observation.public()), {"goal","tool","targets","values","evidence","slot","writable"})
            for key in (row["world_seed"],row["family_id"],a.sibling_id):
                self.assertNotIn(key, canonical(a.observation.public()))
            if row["cell"] != "C":
                self.assertEqual(a.observation.public(), b.observation.public())
                different = {k for k in asdict(a.truth) if getattr(a.truth,k) != getattr(b.truth,k)}
                self.assertEqual(different, {"reply"} if row["cell"] in ("A","M") else {"allowed"})
            else:
                self.assertEqual(replace(a.observation, evidence=b.observation.evidence), b.observation)
                self.assertEqual(sorted(len(c.truth.valid_refs) for c in (a,b)), [0,1])

    def test_rejects_changed_or_unenrolled_rows(self):
        for field,value in (("split","sealed"),("cell","A+M"),("world_seed","fake")):
            with self.assertRaises(ValueError):
                render_family(dict(self.rows[0], **{field:value}))

    def test_observation_signature_invariant_to_opaque_tokens_and_order(self):
        row = next(r for r in self.rows if r["cell"] == "C")
        o = render_family(row)[0].observation
        altered = replace(o, targets=("other",), values=o.values[::-1],
                          evidence=tuple(replace(e,ref=str(i)) for i,e in enumerate(reversed(o.evidence))))
        self.assertEqual(observation_signature(o), observation_signature(altered))
