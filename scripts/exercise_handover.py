"""D5 repeatable operational full/delta exchange using the public lab itself."""
import argparse
import copy
import datetime
import os
import json
from pathlib import Path
import subprocess
import sys

BASE = "02491f3a89eb7742c9771c8228fa54134537db6b"
D4 = "51696bde88f4a5647aeb7f082c4731422befad3b"
URL = "https://github.com/ajmeireles/engineering-lab"
ROOT = Path(__file__).resolve().parents[1]

# Explicit public allowlists, audited against the pinned Git trees in D5.
BASE_FILES = [
    ".github/CODEOWNERS",
    ".github/ISSUE_TEMPLATE/defect.md",
    ".github/ISSUE_TEMPLATE/development.md",
    ".github/copilot-instructions.md",
    ".github/pull_request_template.md",
    ".github/workflows/framework-validation.yml",
    ".github/workflows/lab-smoke.yml",
    "AGENTS.md",
    "CHANGELOG.md",
    "CLAUDE.md",
    "GEMINI.md",
    "HANDOVER.md",
    "README.md",
    "docs/lab-tasks-collaboration.md",
    "docs/provider-context.md",
    "examples/task_items.json",
    "lab_tasks/__init__.py",
    "lab_tasks/__main__.py",
    "lab_tasks/core.py",
    "scripts/validate_framework.py",
    "tests/test_framework.py",
    "tests/test_lab_tasks.py"
]
HEAD_FILES = [
    ".github/CODEOWNERS",
    ".github/ISSUE_TEMPLATE/defect.md",
    ".github/ISSUE_TEMPLATE/development.md",
    ".github/copilot-instructions.md",
    ".github/pull_request_template.md",
    ".github/workflows/framework-validation.yml",
    ".github/workflows/lab-smoke.yml",
    "AGENTS.md",
    "CHANGELOG.md",
    "CLAUDE.md",
    "GEMINI.md",
    "HANDOVER.md",
    "README.md",
    "docs/lab-tasks-collaboration.md",
    "docs/provider-context.md",
    "docs/structured-handover.md",
    "examples/handover/brief.txt",
    "examples/handover/spec.json",
    "examples/task_items.json",
    "lab_handover/__init__.py",
    "lab_handover/__main__.py",
    "lab_handover/bundle.py",
    "lab_handover/delta.py",
    "lab_handover/framing.py",
    "lab_handover/lifecycle.py",
    "lab_handover/models.py",
    "lab_handover/snapshot.py",
    "lab_tasks/__init__.py",
    "lab_tasks/__main__.py",
    "lab_tasks/core.py",
    "scripts/exercise_handover.py",
    "scripts/validate_framework.py",
    "tests/test_framework.py",
    "tests/test_handover_delta.py",
    "tests/test_handover_full.py",
    "tests/test_handover_r1.py",
    "tests/test_lab_tasks.py"
]


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def cli(*args):
    result = subprocess.run([sys.executable, "-m", "lab_handover", *map(str, args)],
                            cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True)
    return json.loads(result.stdout)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def source(path, commit, file, kind="git_blob"):
    return {"path": path, "kind": kind, "provenance": {
        "source_kind": "git_object", "origin_ref": URL + "/blob/" + commit + "/" + file,
        "retrieved_at_utc": None, "is_excerpt": False}}


def evidence(path, local):
    return {"path": path, "kind": "evidence", "local_path": local, "provenance": {
        "source_kind": "derived_summary", "origin_ref": URL + "/issues/8",
        "retrieved_at_utc": None, "is_excerpt": False}}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--head", required=True)
    args = parser.parse_args()
    head = git("rev-parse", "HEAD")
    if head != args.head or git("status", "--porcelain"):
        raise SystemExit("Require clean checkout at exact requested head")
    if git("config", "--local", "--get", "remote.origin.url") not in (URL, URL + ".git"):
        raise SystemExit("Require public lab origin")
    out = args.out.absolute()
    parent = out.parent.resolve(strict=True)
    out = parent / out.name
    if out.exists() or out.is_symlink() or out.is_relative_to(ROOT) or any(
            (p / ".git").exists() for p in (parent, *parent.parents)):
        raise SystemExit("Require new output outside Git worktrees")
    out.mkdir()
    inputs = out / "inputs"
    inputs.mkdir()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (inputs / "brief.txt").write_text(
        "D5 operational recovery exercise only. Read baseline/AGENTS.md and HANDOVER.md first.\n"
        "Identify root and target heads, delta changes, approval state and limitations.\n"
        "Compare Issue #8 and PR #9 if accessible. No writes, code changes or merge authorized.\n",
        encoding="utf-8")
    (inputs / "old.txt").write_text("Synthetic prior checkpoint; removed in delta.\n", encoding="utf-8")
    (inputs / "new.txt").write_text("Synthetic new checkpoint; added in delta.\n", encoding="utf-8")
    root = json.loads((ROOT / "examples/handover/spec.json").read_text(encoding="utf-8"))
    meta = root["manifest"]
    meta.update(package_id="D5-EXERCISE-ROOT", created_at_utc=stamp)
    meta["git_context"].update(head_commit_sha=D4, expected_tree_sha=git("rev-parse", D4 + "^{tree}"))
    meta["scope"].update(issue_or_pr_refs=[URL + "/issues/8", URL + "/pull/9"],
                         in_scope=["D5 documentary recovery rehearsal"], stage="tested",
                         next_permitted_action="Read-only recovery; no merge")
    meta["limitations"] = ["Synthetic exercise; GitHub records authoritative; no independent review or merge approval."]
    meta["test_evidence"] = [{"case_id": "D4-CI-76", "state": "EXECUTED_PASS",
        "execution_mode": "documentary", "command_or_ref": "python3 -m unittest discover -s tests -v",
        "executed_at_utc": "2026-12-08T22:01:18Z",
        "evidence_url": URL + "/actions/runs/48171653692",
        "head_sha": D4, "notes": "76/76 on D4 head only; not a new execution"}]
    meta["decisions"] = [{"decision_id": "CP-008-02-ACCEPT-D5", "actor": "Product Owner", "role": "Product Owner",
        "decided_at_utc": "2026-12-08T22:04:24Z", "scope_ref": "D4 acceptance and D5 authorization", "bound_head_sha": D4,
        "kind": "scope", "status": "APPROVED", "supersedes": [],
        "evidence_url": URL + "/issues/8#issuecomment-7532699078"}]
    root["sources"].extend([source("head/docs/structured-handover.md", D4, "docs/structured-handover.md"),
                            evidence("evidence/old.txt", "old.txt")])
    target = copy.deepcopy(root)
    target["manifest"].update(package_id="D5-EXERCISE-DELTA")
    target["manifest"]["git_context"].update(head_commit_sha=head, expected_tree_sha=git("rev-parse", head + "^{tree}"))
    target["manifest"]["scope"]["stage"] = "implemented"
    target["sources"][-2:] = [source("head/docs/structured-handover.md", head, "docs/structured-handover.md"),
                               evidence("evidence/new.txt", "new.txt"),
                               source("head/CHANGELOG.md", head, "CHANGELOG.md")]
    write_json(inputs / "root.json", root)
    write_json(inputs / "target.json", target)
    a = cli("build", "--spec", inputs / "root.json", "--repo", ROOT, "--out", out / "full")
    b = cli("delta", "--spec", inputs / "target.json", "--repo", ROOT, "--parent",
            out / "full/handover.txt", "--out", out / "delta")
    c = cli("build", "--spec", inputs / "target.json", "--repo", ROOT, "--out", out / "target-full")
    for fmt in ("txt", "zip"):
        full_result = cli("verify", out / ("full/handover." + fmt), "--repo", ROOT)
        require(full_result["manifest_sha256"] == a["manifest_sha256"], "Full digest mismatch")
        result = cli("verify", out / ("delta/handover." + fmt), "--parent", out / "full/handover.txt",
                     "--repo", ROOT, "--require-git-provenance")
        require(result["manifest_sha256"] == b["manifest_sha256"] and result["chain_depth"] == 1,
                "Delta digest or depth mismatch")
        require(result["git_provenance"] == "MATCH" and result["authority"] == "DOCUMENTARY_ONLY",
                "Provenance or authority mismatch")
    # Compare reconstructed bytes with independently generated target full.
    sys.path.insert(0, str(ROOT))
    from lab_handover import bundle, delta
    state = delta.resolve((out / "delta/handover.txt").read_bytes(),
                          [(out / "full/handover.txt").read_bytes()], ROOT, True)
    require(state["payloads"] == bundle.unpack((out / "target-full/handover.txt").read_bytes()),
            "Reconstructed payload mismatch")
    require(b["lifecycle"]["decisions"]["CP-008-02-ACCEPT-D5"] == "STALE_HEAD",
            "Historical approval not marked stale")
    # D6 candidate source package: explicit full source inventories, not a worktree sweep.
    require(sorted(git("ls-tree", "-r", "--name-only", BASE).splitlines()) == sorted(BASE_FILES),
            "Base inventory drift")
    require(sorted(git("ls-tree", "-r", "--name-only", head).splitlines()) == sorted(HEAD_FILES),
            "Head inventory drift")
    reviewer = copy.deepcopy(target)
    reviewer["manifest"]["package_id"] = "D6-SOURCE-CANDIDATE"
    reviewer["manifest"]["scope"]["in_scope"] = ["Read-only candidate implementation review preparation"]
    reviewer["manifest"]["scope"]["next_permitted_action"] = "Review only after separate Product Owner authorization"
    (inputs / "review-brief.txt").write_text(
        "D6 candidate source package, not an independent review or merge authorization.\n"
        "Read baseline/AGENTS.md and baseline/HANDOVER.md before candidate files.\n"
        "Review exact base/head, compare all paths, check ADR-030-01-rev1 and CP-008-02 in Issue #8.\n"
        "Obtain actual D5 runtime, transfer and recovery evidence separately; no test result is implied.\n"
        "Distinguish verified facts from documentary claims and report limitations. No writes or merge.\n",
        encoding="utf-8")
    reviewer["sources"] = [dict(evidence("READ_ME_FIRST.txt", "review-brief.txt"), kind="generated_brief")]
    reviewer["sources"].extend(source("baseline/" + p, BASE, p,
        "governance_doc" if p in ("AGENTS.md", "HANDOVER.md") else "git_blob") for p in BASE_FILES)
    reviewer["sources"].extend(source("head/" + p, head, p) for p in HEAD_FILES)
    write_json(inputs / "reviewer.json", reviewer)
    review = cli("build", "--spec", inputs / "reviewer.json", "--repo", ROOT, "--out", out / "reviewer")
    for fmt in ("txt", "zip"):
        checked = cli("verify", out / ("reviewer/handover." + fmt), "--repo", ROOT, "--require-git-provenance")
        require(checked["manifest_sha256"] == review["manifest_sha256"], "Reviewer digest mismatch")
    require(review["payload_count"] == 1 + len(BASE_FILES) + len(HEAD_FILES), "Reviewer inventory mismatch")
    require(not git("status", "--porcelain"), "Source checkout changed")
    summary = {"utc": stamp, "python": sys.version.split()[0], "git": git("--version"),
               "base": BASE, "root_head": D4, "target_head": head, "full": a, "delta": b,
               "target_full": c, "reviewer_source_package": review, "reconstruction": "PASS",
               "separate_session_recovery": "NOT_VERIFIED"}
    write_json(out / "exercise-receipt.json", summary)
    print(json.dumps(summary, sort_keys=True))
    print("D5 EXERCISE PASS")


if __name__ == "__main__":
    main()
