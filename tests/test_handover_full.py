"""D2-D3 tests mapped to the approved T03 groups; no network."""
import copy
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import warnings
import zipfile

from lab_handover import bundle, framing, models as m
from lab_handover.snapshot import Git, collect

URL = "https://github.com/example-owner/synthetic-lab"
TIME = "2026-12-08T21:30:21Z"
HERE = Path(__file__).resolve().parents[1]
NOTE = "Portugal — ação\nEND_SECTION\nBEGIN_SECTION {fake}\n".encode("utf-8")


class HandoverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.fixture.cleanup)
        cls.root = Path(cls.fixture.name).resolve()
        cls.repo = cls.root / "source"
        cls.repo.mkdir()
        cls.git("init", "--template=", "-q")
        cls.git("config", "user.name", "Synthetic Test")
        cls.git("config", "user.email", "synthetic@example.invalid")
        cls.git("config", "commit.gpgsign", "false")
        cls.git("config", "core.autocrlf", "false")
        cls.git("config", "remote.origin.url", URL + ".git")
        (cls.repo / "AGENTS.md").write_bytes(b"trusted base policy\n")
        (cls.repo / "HANDOVER.md").write_bytes(b"trusted base handover\n")
        (cls.repo / "notes.txt").write_bytes(b"original\n")
        cls.git("add", "AGENTS.md", "HANDOVER.md", "notes.txt")
        cls.git("commit", "-qm", "base")
        cls.base = cls.git("rev-parse", "HEAD").decode().strip()
        (cls.repo / "AGENTS.md").write_bytes(b"proposed policy; review data only\n")
        (cls.repo / "notes.txt").write_bytes(NOTE)
        (cls.repo / "large.txt").write_bytes(b"x" * (m.MAX_FILE + 1))
        cls.git("add", "AGENTS.md", "notes.txt", "large.txt")
        # A Git symlink mode, independent of OS symlink creation privileges.
        sha = subprocess.run(["git", "-C", str(cls.repo), "hash-object", "-w", "--stdin"],
                             input=b"notes.txt", check=True, stdout=subprocess.PIPE).stdout.decode().strip()
        cls.git("update-index", "--add", "--cacheinfo", "120000," + sha + ",link.txt")
        cls.git("commit", "-qm", "head")
        cls.head = cls.git("rev-parse", "HEAD").decode().strip()
        cls.tree = cls.git("rev-parse", "HEAD^{tree}").decode().strip()
        (cls.repo / "untracked.txt").write_bytes(b"not in selected Git objects\n")

    @classmethod
    def git(cls, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
        return subprocess.run(["git", "-C", str(cls.repo), *args], env=env, check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name).resolve()
        (self.work / "brief.txt").write_bytes(b"Synthetic owner-reviewed brief\n")
        self.spec_path = self.work / "spec.json"
        self.spec = {
            "manifest": {
                "schema_version": 1, "framework_version": "0.2.0",
                "package_id": "SYNTH-FULL-1", "package_kind": "full", "created_at_utc": TIME,
                "repository": {"provider": "github", "owner": "example-owner",
                               "name": "synthetic-lab", "url": URL},
                "git_context": {"base_commit_sha": self.base, "head_commit_sha": self.head,
                                "expected_tree_sha": self.tree, "local_verification_status": "NOT_VERIFIED",
                                "verified_at_utc": None},
                "scope": {"issue_or_pr_refs": [URL + "/issues/1"], "in_scope": ["Synthetic fixture"],
                          "out_of_scope": ["Merge"], "requirement_ids": ["P03-01"],
                          "stage": "proposed", "next_permitted_action": "Read only"},
                "decisions": [], "reviews": [], "test_evidence": [], "blockers": [],
                "limitations": ["Documentary fixture, not authorization"]},
            "sources": [
                {"path": "READ_ME_FIRST.txt", "kind": "generated_brief", "local_path": "brief.txt",
                 "provenance": {"source_kind": "derived_summary", "origin_ref": URL + "/issues/1",
                                "retrieved_at_utc": TIME, "is_excerpt": False}},
                self.source("baseline/AGENTS.md", self.base, "AGENTS.md", "governance_doc"),
                self.source("baseline/HANDOVER.md", self.base, "HANDOVER.md", "governance_doc"),
                self.source("head/notes.txt", self.head, "notes.txt"),
            ]}
        self.write_spec()

    def source(self, name, commit, file, kind="git_blob"):
        return {"path": name, "kind": kind,
                "provenance": {"source_kind": "git_object", "origin_ref": URL + "/blob/" + commit + "/" + file,
                               "retrieved_at_utc": TIME, "is_excerpt": False}}

    def write_spec(self):
        self.spec_path.write_bytes(m.canonical(self.spec))

    def make(self, output="out"):
        self.write_spec()
        receipt = bundle.build(self.spec_path, self.repo, self.work / output)
        return self.work / output, receipt

    def get_git(self):
        return Git(self.repo, self.spec["manifest"]["repository"], self.spec["manifest"]["git_context"])

    def cli(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "-m", "lab_handover", *map(str, args)],
                              cwd=HERE, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)

    def test_t03_01_valid_minimal_spec(self):
        self.spec["sources"].pop()
        self.assertEqual(m.spec(m.parse(m.canonical(self.spec))), self.spec)

    def test_t03_02_full_schema_round_trip(self):
        folder, _ = self.make()
        payloads = framing.decode((folder / "handover.txt").read_bytes())
        meta = m.manifest(m.parse(payloads["manifest.json"]))
        self.assertEqual(m.canonical(meta), payloads["manifest.json"])
        self.assertEqual(meta["framework_version"], "0.2.0")
        self.assertEqual(len(meta["payloads"]), 4)

    def test_t03_03_wrong_missing_unknown_fields(self):
        for version in (True, "1", None, 2):
            bad = copy.deepcopy(self.spec)
            bad["manifest"]["schema_version"] = version
            with self.subTest(version=version), self.assertRaises(m.Invalid):
                m.spec(bad)
        for key in ("missing", "extra"):
            bad = copy.deepcopy(self.spec)
            if key == "missing":
                del bad["manifest"]["scope"]
            else:
                bad["manifest"]["surprise"] = 1
            with self.subTest(key=key), self.assertRaises(m.Invalid):
                m.spec(bad)

    def test_t03_04_json_rejection(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}',
                    b'{"x":1.5}', br'"\ud800"', b'\xef\xbb\xbf{}', b'\xff', b'[' * 65 + b']' * 65,
                    b'{"x":' + b'9' * 100 + b'}'):
            with self.subTest(raw=raw[:20]), self.assertRaises(m.Invalid):
                m.parse(raw)

    def decision(self, **overrides):
        record = {"decision_id": "D-1", "actor": "Owner", "role": "Product Owner",
                  "decided_at_utc": TIME, "scope_ref": "P03-01", "bound_head_sha": self.head,
                  "kind": "scope", "status": "APPROVED", "supersedes": [], "evidence_url": URL + "/issues/1"}
        record.update(overrides)
        return record

    def test_t03_05_decision_ids_and_prior_references(self):
        one = self.decision()
        two = self.decision(decision_id="D-2", supersedes=["D-1"])
        m.decisions([one, two])
        for records in ([one, one], [two], [one, self.decision(decision_id="D-2", supersedes=["D-2"])],
                        [self.decision(role="Developer")], [self.decision(evidence_url=None)]):
            with self.assertRaises(m.Invalid):
                m.decisions(records)

    def test_t03_06_documentary_approval_never_grants_authority(self):
        with self.assertRaises(m.Invalid):
            m.decisions([self.decision(kind="merge_authorization", bound_head_sha=None)])
        # Historical approvals are evidence, not current authorization. Full
        # stale-head disposition/decision lifecycle belongs to D4.
        self.spec["manifest"]["decisions"] = [self.decision(kind="merge_authorization", bound_head_sha=self.base)]
        folder, _ = self.make()
        result = bundle.verify_data((folder / "handover.txt").read_bytes(), self.repo)
        self.assertEqual(result["authority"], "DOCUMENTARY_ONLY")

    def test_t03_07_documentary_review_and_test_schema(self):
        review = {"review_id": "R-1", "tool_or_surface": "Synthetic web assistant",
                  "model_identity": "unknown", "model_identity_status": "unknown", "role": "Architect",
                  "reviewed_base_sha": self.base, "reviewed_head_sha": self.head,
                  "execution_mode": "documentary_only", "verdict": "APPROVE WITH CONDITIONS",
                  "limitations": ["No execution"], "findings": []}
        planned = {"case_id": "T-1", "state": "PLANNED", "execution_mode": "none",
                   "command_or_ref": None, "executed_at_utc": None, "evidence_url": None, "notes": "Planned"}
        m.reviews([review])
        m.tests([planned])
        with self.assertRaises(m.Invalid):
            m.reviews([dict(review, model_identity_status="verified")])
        with self.assertRaises(m.Invalid):
            m.tests([dict(planned, state="EXECUTED_PASS")])

    def test_t03_08_utc_and_source_dates(self):
        for value in ("2026-12-08", "2026-12-08T21:30:21+00:00", "2026-02-30T00:00:00Z"):
            with self.assertRaises(m.Invalid):
                m.utc(value)
        folder, _ = self.make()
        meta = m.parse(framing.decode((folder / "handover.txt").read_bytes())["manifest.json"])
        self.assertEqual(meta["created_at_utc"], TIME)
        self.assertEqual(meta["payloads"][0]["provenance"]["retrieved_at_utc"], TIME)

    def test_t03_09_pinned_base_head_objects(self):
        folder, receipt = self.make()
        raw = (folder / "handover.txt").read_bytes()
        files = framing.decode(raw)
        self.assertEqual(files["baseline/AGENTS.md"], b"trusted base policy\n")
        self.assertEqual(files["head/notes.txt"], NOTE)
        self.assertEqual(receipt["git_provenance"], "MATCH")
        self.assertEqual(bundle.verify_data(raw, self.repo)["git_provenance"], "MATCH")

    def test_t03_10_wrong_commit_repo_tree_or_path(self):
        for field in ("base_commit_sha", "expected_tree_sha"):
            bad = copy.deepcopy(self.spec["manifest"]["git_context"])
            bad[field] = "0" * 40
            with self.assertRaises(m.Invalid):
                Git(self.repo, self.spec["manifest"]["repository"], bad)
        wrong_repo = {"provider": "github", "owner": "other", "name": "synthetic", "url": "https://github.com/other/synthetic"}
        with self.assertRaises(m.Invalid):
            Git(self.repo, wrong_repo, self.spec["manifest"]["git_context"])
        with self.assertRaises(m.Invalid):
            self.get_git().blob(URL + "/blob/" + self.head + "/absent.txt")

    def test_t03_10_offline_and_required_provenance(self):
        folder, _ = self.make()
        raw = (folder / "handover.zip").read_bytes()
        self.assertEqual(bundle.verify_data(raw)["git_provenance"], "NOT_VERIFIED")
        with self.assertRaises(m.Invalid):
            bundle.verify_data(raw, require_git=True)

    def test_t03_11_explicit_inventory_only(self):
        folder, _ = self.make()
        payloads = framing.decode((folder / "handover.txt").read_bytes())
        self.assertEqual(set(payloads), {"READ_ME_FIRST.txt", "baseline/AGENTS.md", "baseline/HANDOVER.md",
                                        "head/notes.txt", "manifest.json"})
        with self.assertRaises(m.Invalid):
            self.get_git().blob(URL + "/blob/" + self.head + "/untracked.txt")

    def test_t03_12_nonregular_git_mode_and_evidence_symlink(self):
        with self.assertRaises(m.Invalid):
            self.get_git().blob(URL + "/blob/" + self.head + "/link.txt")
        if hasattr(os, "symlink") and os.name != "nt":
            (self.work / "link").symlink_to(self.work / "brief.txt")
            self.spec["sources"][0]["local_path"] = "link"
            self.write_spec()
            with self.assertRaises(m.Invalid):
                bundle.build(self.spec_path, self.repo, self.work / "out")
            self.assertFalse((self.work / "out").exists())

    def test_t03_13_path_rules(self):
        for value in ("../a", "/a", "a\\b", "a//b", "a/./b", ".git/config", "C:a", "CON", "a.", "a\u0085b", "a\ud800b"):
            with self.subTest(value=value), self.assertRaises(m.Invalid):
                m.path(value)
        for paths in (["x", "X"], ["a", "a/b"], ["A/x", "a/y"], ["same", "same"]):
            with self.assertRaises(m.Invalid):
                m.inventory(paths)

    def test_t03_14_utf8_bytes_and_final_lf(self):
        folder, _ = self.make()
        raw = (folder / "handover.txt").read_bytes()
        self.assertEqual(framing.decode(raw)["head/notes.txt"], NOTE)
        self.assertTrue(NOTE.endswith(b"\n"))

    def test_t03_15_delimiter_like_text(self):
        folder, _ = self.make()
        files = framing.decode((folder / "handover.txt").read_bytes())
        self.assertIn(b"END_SECTION\nBEGIN_SECTION", files["head/notes.txt"])

    def test_t03_16_byte_count_excludes_framing_separator(self):
        folder, _ = self.make()
        raw = (folder / "handover.txt").read_bytes()
        needle = m.canonical({"path": "head/notes.txt", "byte_length": len(NOTE), "sha256": m.sha256(NOTE)})
        self.assertIn(framing.START + needle + NOTE + framing.END, raw)

    def test_t03_17_truncated_extra_bad_final_and_length(self):
        folder, _ = self.make()
        raw = (folder / "handover.txt").read_bytes()
        for bad in (raw[:-1], raw + b"x", raw.replace(b"END_PACKAGE 5\n", b"END_PACKAGE 6\n"),
                    raw.replace(b'"byte_length":' + str(len(NOTE)).encode(), b'"byte_length":0', 1)):
            with self.assertRaises(m.Invalid):
                framing.decode(bad)

    def test_t03_18_tampering_and_provenance_boundary(self):
        folder, _ = self.make()
        raw = (folder / "handover.txt").read_bytes()
        with self.assertRaises(m.Invalid):
            framing.decode(raw.replace(NOTE, b"x" * len(NOTE)))
        files = framing.decode(raw)
        files["head/notes.txt"] = b"changed\n"
        with self.assertRaises(m.Invalid):
            bundle.verify_data(framing.encode(files))
        # A self-consistent forgery is not authenticated by internal hashes.
        meta = m.parse(files["manifest.json"])
        item = next(e for e in meta["payloads"] if e["path"] == "head/notes.txt")
        item.update(byte_length=len(b"changed\n"), sha256=m.sha256(b"changed\n"))
        item["provenance"]["git_blob_sha"] = m.blob_sha(b"changed\n")
        files["manifest.json"] = m.canonical(meta)
        altered = framing.encode(files)
        self.assertEqual(bundle.verify_data(altered)["git_provenance"], "NOT_VERIFIED")
        with self.assertRaises(m.Invalid):
            bundle.verify_data(altered, self.repo)

    def make_noncanonical_zip(self, entries, compress=zipfile.ZIP_STORED):
        stream = io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(stream, "w") as archive:
                for name, value in entries:
                    info = zipfile.ZipInfo(name, bundle.ZIP_TIME)
                    info.create_system = 3
                    info.external_attr = (stat.S_IFREG | 0o644) << 16
                    info.compress_type = compress
                    archive.writestr(info, value)
        return stream.getvalue()

    def test_t03_19_zip_unsafe_duplicate_extra_and_noncanonical(self):
        folder, _ = self.make()
        raw = (folder / "handover.zip").read_bytes()
        files = bundle.zip_decode(raw)
        entries = [(p, files[p]) for p in framing.order(files)]
        for bad in (raw + b"trailing", raw[:-5],
                    self.make_noncanonical_zip(entries + [entries[0]]),
                    self.make_noncanonical_zip(entries + [("../evil", b"x")]),
                    self.make_noncanonical_zip(entries, zipfile.ZIP_DEFLATED)):
            with self.assertRaises(m.Invalid):
                bundle.zip_decode(bad)
        files["extra.txt"] = b"extra"
        with self.assertRaises(m.Invalid):
            bundle.verify_data(bundle.zip_encode(files))

    def test_t03_20_limits(self):
        with self.assertRaises(m.Invalid):
            self.get_git().blob(URL + "/blob/" + self.head + "/large.txt")
        bad = copy.deepcopy(self.spec)
        bad["sources"] = bad["sources"] * 100
        with self.assertRaises(m.Invalid):
            m.spec(bad)
        folder, _ = self.make()
        raw = (folder / "handover.zip").read_bytes()
        with mock.patch.object(m, "MAX_CONTAINER", len(raw) - 1):
            with self.assertRaises(m.Invalid):
                bundle.zip_decode(raw)
        with mock.patch.object(m, "MAX_TOTAL", 1):
            with self.assertRaises(m.Invalid):
                bundle.zip_decode(raw)

    def test_t03_21_determinism(self):
        a, ra = self.make("a")
        self.spec["sources"].reverse()
        b, rb = self.make("b")
        self.assertEqual(ra, rb)
        for name in ("handover.txt", "handover.zip", "receipt.json"):
            self.assertEqual((a / name).read_bytes(), (b / name).read_bytes())

    def test_t03_22_txt_zip_equivalence(self):
        folder, _ = self.make()
        txt, zp = (folder / "handover.txt").read_bytes(), (folder / "handover.zip").read_bytes()
        self.assertEqual(framing.decode(txt), bundle.zip_decode(zp))
        self.assertNotEqual(m.sha256(txt), m.sha256(zp))

    def test_t03_27_cli_codes_and_no_partial_output(self):
        result = self.cli("build", "--spec", self.spec_path, "--repo", self.repo, "--out", self.work / "out")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(json.loads(result.stdout)["git_provenance"], "MATCH")
        path = self.work / "out/handover.txt"
        ok = self.cli("verify", path, "--repo", self.repo, "--require-git-provenance")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        for args, code in ((("delta",), 2), (("verify", path, "--bogus"), 2),
                           (("verify", path, "--repo", self.repo, "--repo", self.repo), 2),
                           (("verify", path, "--require-git-provenance"), 1),
                           (("verify", self.work / "missing"), 1)):
            result = self.cli(*args)
            self.assertEqual(result.returncode, code)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(str(self.work).encode(), result.stderr)

    def test_t03_28_destination_and_no_repository_mutation(self):
        before = self.git("status", "--porcelain")
        head = self.git("rev-parse", "HEAD")
        folder, _ = self.make()
        with self.assertRaises(m.Invalid):
            bundle.build(self.spec_path, self.repo, folder)
        with self.assertRaises(m.Invalid):
            bundle.build(self.spec_path, self.repo, self.repo / "must-not-exist")
        self.assertFalse((self.repo / "must-not-exist").exists())
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertFalse(list(self.work.glob(".lab-handover-*")))

    def test_t03_28_read_only_git_invocation(self):
        git = self.get_git()
        with mock.patch("lab_handover.snapshot.subprocess.run") as run:
            run.return_value.stdout = b"commit\n"
            self.assertEqual(git.run("cat-file", "-t", self.head), b"commit\n")
            args, kwargs = run.call_args
            self.assertEqual(args[0][-3:], ["cat-file", "-t", self.head])
            self.assertFalse(kwargs["shell"])
            self.assertEqual(kwargs["env"]["GIT_ALLOW_PROTOCOL"], "")
            self.assertEqual(kwargs["env"]["GIT_NO_LAZY_FETCH"], "1")


if __name__ == "__main__":
    unittest.main()
