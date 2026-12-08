"""D4 chain and documentary lifecycle tests, using the existing synthetic fixture."""
import copy
import json
from pathlib import Path
import unittest
from unittest import mock

import test_handover_full as full
from lab_handover import bundle, delta, framing, lifecycle, models as m


class DeltaTests(unittest.TestCase):
    # Reuse setup without inheriting or duplicating the 26 prior test methods.
    setUpClass = classmethod(full.HandoverTests.setUpClass.__func__)
    git = classmethod(full.HandoverTests.git.__func__)
    setUp = full.HandoverTests.setUp
    source = full.HandoverTests.source
    write_spec = full.HandoverTests.write_spec
    make = full.HandoverTests.make
    cli = full.HandoverTests.cli
    decision = full.HandoverTests.decision

    def start(self, decisions=(), reviews=()):
        """Build a root at base, then prepare a complete target spec at head."""
        next_spec = copy.deepcopy(self.spec)
        self.spec["manifest"]["git_context"].update(
            head_commit_sha=self.base, expected_tree_sha=self.git("rev-parse", self.base + "^{tree}").decode().strip())
        self.spec["manifest"]["decisions"] = list(decisions)
        self.spec["manifest"]["reviews"] = list(reviews)
        self.spec["sources"][-1] = self.source("head/notes.txt", self.base, "notes.txt")
        self.spec["sources"].append(self.evidence("evidence/old.txt"))
        root, _ = self.make("root")
        self.spec = next_spec
        self.spec["manifest"]["package_id"] = "SYNTH-DELTA-1"
        self.spec["manifest"]["decisions"] = list(decisions)
        self.spec["manifest"]["reviews"] = list(reviews)
        self.spec["sources"].append(self.evidence("evidence/new.txt"))
        self.write_spec()
        return root / "handover.txt"

    def evidence(self, path):
        return {"path": path, "kind": "evidence", "local_path": "brief.txt",
                "provenance": {"source_kind": "owner_supplied_file", "origin_ref": full.URL + "/issues/1",
                               "retrieved_at_utc": full.TIME, "is_excerpt": False}}

    def increment(self, parents, name="delta"):
        self.write_spec()
        out = self.work / name
        receipt = delta.build_delta(self.spec_path, self.repo, out, parents)
        return out, receipt

    def package(self, path):
        return bundle.unpack(Path(path).read_bytes())

    def review(self, **overrides):
        data = {"review_id": "R-1", "tool_or_surface": "Synthetic web assistant",
                "model_identity": "unknown", "model_identity_status": "unknown", "role": "Reviewer",
                "reviewed_base_sha": self.base, "reviewed_head_sha": self.head,
                "execution_mode": "documentary_only", "verdict": "APPROVE WITH CONDITIONS",
                "limitations": ["No execution or verified model independence"],
                "input_refs": [full.URL + "/issues/1"], "access_mode": "supplied_package",
                "reviewed_at_utc": full.TIME, "execution_refs": [], "independence_status": "not_verified",
                "findings": [{"finding_id": "F-1", "severity": "LOW", "file_path": "notes.txt",
                              "line_range": "1", "summary": "Synthetic observation",
                              "evidence_ref": full.URL + "/issues/1", "disposition": "OPEN"}]}
        data.update(overrides)
        return data

    def test_t03_23_add_modify_delete_equivalent_full(self):
        root = self.start()
        folder, receipt = self.increment([root])
        raw = (folder / "handover.txt").read_bytes()
        files = bundle.unpack(raw)
        meta = m.parse(files["manifest.json"])
        info = meta["delta"]
        self.assertEqual(meta["package_kind"], "delta")
        self.assertEqual([x["path"] for x in info["added"]], ["evidence/new.txt"])
        self.assertEqual([x["path"] for x in info["modified"]], ["head/notes.txt"])
        self.assertEqual([x["path"] for x in info["deleted"]], ["evidence/old.txt"])
        self.assertEqual(set(files), {"manifest.json", "head/notes.txt", "evidence/new.txt"})
        self.assertEqual(info["parent_manifest_sha256"], m.sha256(self.package(root)["manifest.json"]))
        self.assertEqual(info["modified"][0]["prior_sha256"], m.sha256(b"original\n"))
        self.assertEqual(info["modified"][0]["new_sha256"], m.sha256(full.NOTE))
        state = delta.resolve(raw, [root.read_bytes()], self.repo)
        target, _ = self.make("full-target")
        self.assertEqual(state["payloads"], self.package(target / "handover.txt"))
        self.assertEqual(receipt["chain_depth"], 1)
        self.assertEqual(receipt["git_provenance"], "MATCH")
        self.assertEqual(bundle.zip_decode((folder / "handover.zip").read_bytes()), files)

    def test_t03_23_deterministic_delta(self):
        root = self.start()
        a, ra = self.increment([root], "a")
        self.spec["sources"].reverse()
        b, rb = self.increment([root.parent / "handover.zip"], "b")
        self.assertEqual(ra, rb)
        for name in ("handover.txt", "handover.zip", "receipt.json"):
            self.assertEqual((a / name).read_bytes(), (b / name).read_bytes())

    def test_t03_24_wrong_parent_and_sequence(self):
        root = self.start()
        folder, _ = self.increment([root])
        raw = (folder / "handover.txt").read_bytes()
        for parents in ([], [raw], [root.read_bytes(), root.read_bytes()]):
            with self.assertRaises(m.Invalid):
                bundle.verify_data(raw, parents=parents)
        for field, val in (("parent_manifest_sha256", "0" * 64), ("sequence_number", 2),
                           ("parent_package_id", "wrong"), ("parent_head_sha", "0" * 40),
                           ("target_head_sha", "0" * 40)):
            files = bundle.unpack(raw)
            meta = m.parse(files["manifest.json"])
            meta["delta"][field] = val
            files["manifest.json"] = m.canonical(meta)
            with self.subTest(field=field), self.assertRaises(m.Invalid):
                bundle.verify_data(framing.encode(files), parents=[root.read_bytes()])

    def test_t03_24_replayed_id_and_revisited_head(self):
        root = self.start()
        folder, _ = self.increment([root])
        first = folder / "handover.txt"
        with self.assertRaises(m.Invalid):
            bundle.verify_data(first.read_bytes(), parents=[root.read_bytes(), first.read_bytes()])
        # A fresh package ID is required, even for metadata-only checkpoints.
        with self.assertRaises(m.Invalid):
            self.increment([root, first], "duplicate")
        self.spec["manifest"]["package_id"] = "REVISIT"
        self.spec["manifest"]["git_context"].update(
            head_commit_sha=self.base, expected_tree_sha=self.git("rev-parse", self.base + "^{tree}").decode().strip())
        self.spec["sources"][3] = self.source("head/notes.txt", self.base, "notes.txt")
        with self.assertRaises(m.Invalid):
            self.increment([root, first], "revisit")
        self.assertFalse((self.work / "revisit").exists())

    def test_t03_25_missing_extra_and_wrong_inventory(self):
        root = self.start()
        folder, _ = self.increment([root])
        raw = (folder / "handover.txt").read_bytes()
        for op in ("missing", "extra", "modified_bytes", "overlap", "inventory", "prior_hash"):
            files = bundle.unpack(raw)
            meta = m.parse(files["manifest.json"])
            if op == "missing":
                del files["evidence/new.txt"]
            elif op == "extra":
                files["extra.txt"] = b"x"
            elif op == "modified_bytes":
                files["head/notes.txt"] = b"wrong\n"
            elif op == "overlap":
                meta["delta"]["deleted"].append(meta["delta"]["added"][0])
            elif op == "inventory":
                meta["delta"]["resulting_inventory"][0]["sha256"] = "0" * 64
            else:
                meta["delta"]["modified"][0]["prior_entry_sha256"] = "0" * 64
            files["manifest.json"] = m.canonical(meta)
            with self.subTest(op=op), self.assertRaises(m.Invalid):
                bundle.verify_data(framing.encode(files), parents=[root.read_bytes()])

    def test_t03_26_metadata_only_and_mixed_chain(self):
        root = self.start()
        first, _ = self.increment([root], "first")
        self.spec["manifest"]["package_id"] = "SYNTH-DELTA-2"
        self.spec["manifest"]["limitations"].append("New documentary checkpoint")
        second, _ = self.increment([root.parent / "handover.zip", first / "handover.txt"], "second")
        files = self.package(second / "handover.zip")
        self.assertEqual(set(files), {"manifest.json"})
        result = bundle.verify_data((second / "handover.zip").read_bytes(), self.repo,
                                    parents=[root.read_bytes(), (first / "handover.zip").read_bytes()])
        self.assertEqual(result["chain_depth"], 2)
        self.assertEqual(result["git_provenance"], "MATCH")
        self.assertEqual(m.parse(files["manifest.json"])["delta"]["parent_manifest_sha256"],
                         m.sha256(self.package(first / "handover.txt")["manifest.json"]))

    def test_t03_26_actual_32_link_limit_and_full_fallback(self):
        root = self.start()
        state = delta.resolve(root.read_bytes())
        target, _ = self.make("target")
        full_files = self.package(target / "handover.txt")
        meta = m.parse(full_files["manifest.json"])
        chain = [root.read_bytes()]
        for n in range(1, 33):
            meta = dict(meta, package_id="CHAIN-" + str(n))
            selected = delta.make_delta(state, meta, full_files)
            state = delta.apply(state, selected)
            chain.append(framing.encode(selected))
        result = bundle.verify_data(chain[-1], parents=iter(chain[:-1]))
        self.assertEqual(result["chain_depth"], 32)
        with self.assertRaises(m.Invalid):
            delta.make_delta(state, dict(meta, package_id="CHAIN-33"), full_files)
        with self.assertRaises(m.Invalid):
            bundle.verify_data(chain[-1], parents=iter(chain))
        fresh = bundle.verify_data((target / "handover.txt").read_bytes())
        self.assertEqual(fresh["chain_depth"], 0)

    def test_t03_05_append_only_and_explicit_supersession(self):
        old = self.decision(bound_head_sha=self.base)
        root = self.start([old])
        self.spec["manifest"]["decisions"] = [dict(old, actor="Changed")]
        with self.assertRaises(m.Invalid):
            self.increment([root], "rewritten")
        self.spec["manifest"]["decisions"] = []
        with self.assertRaises(m.Invalid):
            self.increment([root], "deleted")
        new = self.decision(decision_id="D-2", bound_head_sha=self.base, status="REJECTED")
        self.spec["manifest"]["decisions"] = [old, new]
        with self.assertRaises(m.Invalid):
            self.increment([root], "conflict")
        new["supersedes"] = ["D-1"]
        self.spec["manifest"]["decisions"] = [old, new]
        out, receipt = self.increment([root], "supersession")
        self.assertEqual(receipt["lifecycle"]["decisions"], {"D-1": "SUPERSEDED", "D-2": "REJECTED"})
        stored = m.parse(self.package(out / "handover.txt")["manifest.json"])
        self.assertEqual(stored["decisions"][0], old)

    def test_t03_05_nonowner_cannot_supersede_owner(self):
        old = self.decision(bound_head_sha=self.base)
        root = self.start([old])
        new = self.decision(decision_id="D-2", status="REJECTED", role="Developer",
                            bound_head_sha=self.base, supersedes=["D-1"])
        self.spec["manifest"]["decisions"] = [old, new]
        with self.assertRaises(m.Invalid):
            self.increment([root])

    def test_t03_06_old_approval_stale_and_new_wrong_head_rejected(self):
        old = self.decision(kind="merge_authorization", bound_head_sha=self.base)
        root = self.start([old])
        _, receipt = self.increment([root], "stale")
        self.assertEqual(receipt["lifecycle"]["decisions"]["D-1"], "STALE_HEAD")
        self.assertEqual(receipt["lifecycle"]["execution_authority"], "NONE")
        new = self.decision(decision_id="D-2", kind="merge_authorization", bound_head_sha=self.base,
                            supersedes=["D-1"])
        self.spec["manifest"]["decisions"].append(new)
        with self.assertRaises(m.Invalid):
            self.increment([root], "wrong-head")
        new["bound_head_sha"] = self.head
        _, receipt = self.increment([root], "new-head")
        self.assertEqual(receipt["lifecycle"]["decisions"], {"D-1": "SUPERSEDED", "D-2": "APPROVED"})
        self.assertEqual(receipt["authority"], "DOCUMENTARY_ONLY")

    def test_t03_07_review_attestation_and_owner_disposition(self):
        root = self.start()
        review = self.review()
        self.spec["manifest"]["reviews"] = [review]
        out, receipt = self.increment([root], "review")
        item = receipt["lifecycle"]["reviews"]["R-1"]
        self.assertEqual(item["independence"], "NOT_VERIFIED")
        self.assertEqual(item["findings"]["F-1"]["owner_disposition"], "NOT_VERIFIED")
        self.spec["manifest"]["package_id"] = "OWNER-DISPOSITION"
        self.spec["manifest"]["decisions"] = [self.decision(kind="review_disposition",
            review_id="R-1", finding_id="F-1", finding_disposition="ACCEPTED_WITH_LIMITATIONS")]
        _, receipt = self.increment([root, out / "handover.txt"], "accepted")
        item = receipt["lifecycle"]["reviews"]["R-1"]
        self.assertEqual(item["findings"]["F-1"]["owner_disposition"], "ACCEPTED_WITH_LIMITATIONS")
        self.assertEqual(item["verdict"], "APPROVE WITH CONDITIONS")
        self.assertEqual(review["findings"][0]["disposition"], "OPEN")

    def test_t03_07_missing_inconsistent_review_fields_and_rewrite(self):
        root = self.start()
        for op in ("missing", "empty_inputs", "false_execution", "wrong_base"):
            review = self.review()
            if op == "missing":
                del review["access_mode"]
            elif op == "empty_inputs":
                review["input_refs"] = []
            elif op == "false_execution":
                review["execution_mode"] = "independently_executed"
            else:
                review["reviewed_base_sha"] = "0" * 40
            self.spec["manifest"]["reviews"] = [review]
            with self.subTest(op=op), self.assertRaises(m.Invalid):
                self.increment([root], op)
        self.spec["manifest"]["reviews"] = [self.review()]
        out, _ = self.increment([root], "original")
        self.spec["manifest"]["package_id"] = "REWRITE"
        self.spec["manifest"]["reviews"][0]["verdict"] = "APPROVE"
        with self.assertRaises(m.Invalid):
            self.increment([root, out / "handover.txt"], "rewritten")

    def test_t03_07_disposition_must_reference_exact_review(self):
        root = self.start()
        self.spec["manifest"]["reviews"] = [self.review()]
        for fields in ({"finding_id": "absent"}, {"bound_head_sha": self.base}, {"role": "Developer"}):
            values = dict(kind="review_disposition", review_id="R-1", finding_id="F-1",
                          finding_disposition="RESOLVED")
            values.update(fields)
            self.spec["manifest"]["decisions"] = [self.decision(**values)]
            with self.assertRaises(m.Invalid):
                self.increment([root])

    def test_t03_27_cli_delta_and_verify(self):
        root = self.start()
        out = self.work / "cli-delta"
        result = self.cli("delta", "--spec", self.spec_path, "--repo", self.repo, "--parent", root,
                          "--out", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["chain_depth"], 1)
        raw = out / "handover.zip"
        for args, code in ((("verify", raw), 1), (("verify", raw, "--parent", root), 0),
                           (("verify", raw, "--parent", root, "--require-git-provenance"), 1),
                           (("verify", raw, "--parent", root, "--repo", self.repo), 0),
                           (("delta", "--spec", self.spec_path, "--repo", self.repo, "--out", out), 2)):
            result = self.cli(*args)
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(str(self.work).encode(), result.stderr)

    def test_t03_28_no_partial_publish_or_git_mutation(self):
        root = self.start()
        before = self.git("status", "--porcelain")
        head = self.git("rev-parse", "HEAD")
        folder, _ = self.increment([root])
        with self.assertRaises(m.Invalid):
            self.increment([root])
        with self.assertRaises(m.Invalid):
            self.increment([root, root], "bad")
        self.assertFalse((self.work / "bad").exists())
        self.assertFalse(list(self.work.glob(".lab-handover-*")))
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)


if __name__ == "__main__":
    unittest.main()
