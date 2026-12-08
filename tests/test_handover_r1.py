"""D6-R1 regressions, independent of the preserved 76 test methods."""
import unittest

import test_handover_full as full
import test_handover_delta as old
from lab_handover import bundle, framing, models as m


class RemediationTests(unittest.TestCase):
    setUpClass = classmethod(full.HandoverTests.setUpClass.__func__)
    git = classmethod(full.HandoverTests.git.__func__)
    setUp = full.HandoverTests.setUp
    source = full.HandoverTests.source
    write_spec = full.HandoverTests.write_spec
    make = full.HandoverTests.make
    cli = full.HandoverTests.cli
    decision = full.HandoverTests.decision
    start = old.DeltaTests.start
    evidence = old.DeltaTests.evidence
    increment = old.DeltaTests.increment
    package = old.DeltaTests.package
    review = old.DeltaTests.review

    def legacy(self, field, record):
        folder, _ = self.make("legacy-original")
        files = self.package(folder / "handover.txt")
        meta = m.parse(files["manifest.json"])
        meta[field] = [record]
        files["manifest.json"] = m.canonical(meta)
        return framing.encode(files)

    def test_r1_f01_stale_first_encounter_rejected(self):
        record = self.decision(kind="merge_authorization", bound_head_sha=self.head)
        root = self.start([record])
        self.assertEqual(bundle.verify_data(root.read_bytes())["lifecycle"]["decisions"]["D-1"], "STALE_HEAD")
        with self.assertRaisesRegex(m.Invalid, "stale_approval"):
            self.increment([root])
        self.assertFalse((self.work / "delta").exists())

    def test_r1_f01_explicit_supersession_permits_transition(self):
        record = self.decision(kind="merge_authorization", bound_head_sha=self.head)
        root = self.start([record])
        new = self.decision(decision_id="D-2", kind="merge_authorization", bound_head_sha=self.head,
                            supersedes=["D-1"])
        self.spec["manifest"]["decisions"].append(new)
        folder, result = self.increment([root])
        self.assertEqual(result["lifecycle"]["decisions"], {"D-1": "SUPERSEDED", "D-2": "APPROVED"})
        self.assertEqual(result["lifecycle"]["execution_authority"], "NONE")
        self.assertEqual(bundle.verify_data((folder / "handover.zip").read_bytes(),
                         parents=[root.read_bytes()])["lifecycle"], result["lifecycle"])

    def test_r1_f01_scope_approval_cannot_reactivate_either(self):
        root = self.start([self.decision(bound_head_sha=self.head)])
        with self.assertRaisesRegex(m.Invalid, "stale_approval"):
            self.increment([root])

    def incomplete_review(self):
        record = self.review(execution_mode="independently_executed", verdict="APPROVE")
        for key in ("access_mode", "input_refs", "reviewed_at_utc", "execution_refs", "independence_status"):
            del record[key]
        return record

    def test_r1_f02_new_full_rejects_incomplete_execution_claim(self):
        self.spec["manifest"]["reviews"] = [self.incomplete_review()]
        self.write_spec()
        result = self.cli("build", "--spec", self.spec_path, "--repo", self.repo, "--out", self.work / "out")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertFalse((self.work / "out").exists())

    def test_r1_f02_legacy_full_retains_claim_but_not_effective_verdict(self):
        raw = self.legacy("reviews", self.incomplete_review())
        receipt = bundle.verify_data(raw, self.repo)
        review = receipt["lifecycle"]["reviews"]["R-1"]
        self.assertEqual(review["verdict"], "APPROVE")
        self.assertEqual(review["reported_execution_mode"], "independently_executed")
        self.assertEqual(review["execution_mode"], "not_verified")
        self.assertEqual(review["effective_verdict"], "NOT_VERIFIED")
        self.assertEqual(review["attestation"], "INCOMPLETE_LEGACY")
        self.assertEqual(review["independence"], "NOT_VERIFIED")

    def test_r1_f02_complete_execution_claim_still_documentary(self):
        self.spec["manifest"]["reviews"] = [self.review(execution_mode="mixed",
            execution_refs=[full.URL + "/actions/runs/1"])]
        _, receipt = self.make()
        review = receipt["lifecycle"]["reviews"]["R-1"]
        self.assertEqual(review["attestation"], "COMPLETE_DOCUMENTARY")
        self.assertEqual(review["execution_mode"], "mixed")
        self.assertEqual(review["independence"], "NOT_VERIFIED")
        self.assertEqual(receipt["authority"], "DOCUMENTARY_ONLY")

    def test_r1_f02_new_delta_requires_complete_claim(self):
        root = self.start()
        self.spec["manifest"]["reviews"] = [self.incomplete_review()]
        with self.assertRaisesRegex(m.Invalid, "review_error"):
            self.increment([root])

    def evidence_record(self, **overrides):
        record = {"case_id": "R1-EVIDENCE", "state": "EXECUTED_PASS", "execution_mode": "automated_local",
                  "executed_at_utc": full.TIME, "command_or_ref": "synthetic unittest",
                  "evidence_url": None, "head_sha": self.head, "notes": "Synthetic claim only"}
        record.update(overrides)
        return record

    def test_r1_f03_future_timestamp_rejected_on_build_and_verify(self):
        record = self.evidence_record(executed_at_utc="2099-01-01T00:00:00Z")
        raw = self.legacy("test_evidence", record)
        with self.assertRaisesRegex(m.Invalid, "test_evidence_error"):
            bundle.verify_data(raw, self.repo)
        self.spec["manifest"]["test_evidence"] = [record]
        with self.assertRaisesRegex(m.Invalid, "test_evidence_error"):
            self.make("future")
        self.assertFalse((self.work / "future").exists())

    def test_r1_f03_new_full_requires_tested_head(self):
        self.spec["manifest"]["test_evidence"] = [self.evidence_record(head_sha=None)]
        with self.assertRaisesRegex(m.Invalid, "test_evidence_error"):
            self.make()

    def test_r1_f03_legacy_missing_head_not_effective_pass(self):
        record = self.evidence_record()
        del record["head_sha"]
        receipt = bundle.verify_data(self.legacy("test_evidence", record), self.repo)
        evidence = receipt["lifecycle"]["test_evidence"]["R1-EVIDENCE"]
        self.assertEqual(evidence["reported_state"], "EXECUTED_PASS")
        self.assertEqual(evidence["effective_state"], "NOT_VERIFIED")
        self.assertEqual(evidence["head_status"], "UNKNOWN")

    def test_r1_f03_historical_head_retained_not_current(self):
        self.spec["manifest"]["test_evidence"] = [self.evidence_record(head_sha=self.base)]
        _, receipt = self.make()
        evidence = receipt["lifecycle"]["test_evidence"]["R1-EVIDENCE"]
        self.assertEqual(evidence["head_status"], "HISTORICAL")
        self.assertEqual(evidence["evidence_status"], "DOCUMENTARY_ONLY")

    def test_r1_f03_new_delta_requires_head_and_coherent_date(self):
        root = self.start()
        for record in (self.evidence_record(head_sha=None),
                       self.evidence_record(executed_at_utc="2099-01-01T00:00:00Z")):
            self.spec["manifest"]["test_evidence"] = [record]
            with self.assertRaisesRegex(m.Invalid, "test_evidence_error"):
                self.increment([root])
        self.assertFalse((self.work / "delta").exists())
        self.spec["manifest"]["test_evidence"] = [self.evidence_record()]
        _, result = self.increment([root])
        self.assertEqual(result["lifecycle"]["test_evidence"]["R1-EVIDENCE"]["head_status"], "CURRENT_HEAD")


if __name__ == "__main__":
    unittest.main()
