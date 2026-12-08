"""Strict JSON v1 domain rules, independent of I/O."""
import datetime as dt
import hashlib
import json
import re
import unicodedata

MAX_FILE = 1024 * 1024
MAX_TOTAL = 16 * MAX_FILE
MAX_CONTAINER = 32 * MAX_FILE
MAX_ENTRIES = 256
MAX_FIELD = 64 * 1024
MAX_DEPTH = 64


class Invalid(ValueError):
    """Fixed diagnostic codes, not user data."""


def need(condition, code="schema_error"):
    if not condition:
        raise Invalid(code)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "json_error")
        result[key] = value
    return result


def reject_constant(_):
    raise Invalid("json_error")


def check_values(value):
    if isinstance(value, str):
        try:
            need(len(value.encode("utf-8")) <= MAX_FIELD, "limit_error")
        except UnicodeError:
            raise Invalid("encoding_error") from None
        need("\0" not in value)
    elif isinstance(value, dict):
        for key, item in value.items():
            check_values(key)
            check_values(item)
    elif isinstance(value, list):
        for item in value:
            check_values(item)
    else:
        need(value is None or type(value) in (bool, int))


def bounded_int(value):
    need(len(value) <= 20, "limit_error")
    return int(value)


def parse(raw):
    need(len(raw) <= MAX_FILE, "limit_error")
    try:
        text = raw.decode("utf-8")
        need(not text.startswith("\ufeff"), "encoding_error")
        depth, quoted, escaped = 0, False, False
        for char in text:
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted = True
            elif char in "[{":
                depth += 1
                need(depth <= MAX_DEPTH, "limit_error")
            elif char in "]}":
                depth -= 1
        value = json.loads(text, object_pairs_hook=pairs, parse_constant=reject_constant, parse_int=bounded_int)
        check_values(value)
        return value
    except (UnicodeError, RecursionError, ValueError) as exc:
        if isinstance(exc, Invalid):
            raise
        raise Invalid("json_error") from None


def canonical(value):
    check_values(value)
    try:
        raw = (json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    except (UnicodeError, ValueError, RecursionError):
        raise Invalid("json_error") from None
    need(len(raw) <= MAX_FILE, "limit_error")
    return raw


def obj(value, required, optional=()):
    need(type(value) is dict)
    need(set(required) <= set(value) <= set(required) | set(optional))
    return value


def string(value, nullable=False):
    if nullable and value is None:
        return
    need(type(value) is str and bool(value.strip()))


def ident(value):
    string(value)
    need(value == value.strip() and all(unicodedata.category(c) not in ("Cc", "Cs") for c in value))


def enum(value, options):
    need(type(value) is str and value in options)


def hexstr(value, length, nullable=False):
    if nullable and value is None:
        return
    need(type(value) is str and re.fullmatch("[0-9a-f]{%d}" % length, value) is not None)


def utc(value, nullable=False):
    if nullable and value is None:
        return
    need(type(value) is str and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value) is not None)
    try:
        dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise Invalid("schema_error") from None


def array(value):
    need(type(value) is list)
    return value


def strings(value):
    for item in array(value):
        string(item)


def unique_ids(value, field):
    ids = set()
    for item in array(value):
        need(type(item) is dict and field in item)
        ident(item[field])
        need(item[field] not in ids)
        ids.add(item[field])
    return value


def path(value):
    ident(value)
    need(unicodedata.normalize("NFC", value) == value, "path_error")
    for part in value.split("/"):
        need(part not in ("", ".", "..") and part.casefold() != ".git", "path_error")
        need(part == part.strip() and not part.endswith("."), "path_error")
        need(not any(c in '\\:*?"<>|' or ord(c) < 32 or ord(c) == 127 for c in part), "path_error")
        need(not re.fullmatch(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?",
                              part, re.IGNORECASE), "path_error")
    return value


def inventory(paths):
    seen = set()
    spellings = {}
    for name in paths:
        path(name)
        key = name.casefold()
        need(key not in seen, "path_error")
        seen.add(key)
        parts = name.split("/")
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            folded = prefix.casefold()
            need(folded not in spellings or spellings[folded] == prefix, "path_error")
            spellings[folded] = prefix
    for key in seen:
        parts = key.split("/")
        need(not any("/".join(parts[:i]) in seen for i in range(1, len(parts))), "path_error")


def repo_url(repo):
    obj(repo, ("provider", "owner", "name", "url"))
    need(repo["provider"] == "github")
    for field in ("owner", "name"):
        need(type(repo[field]) is str and re.fullmatch(r"[A-Za-z0-9_.-]+", repo[field]) is not None
             and repo[field] not in (".", ".."))
    expected = "https://github.com/" + repo["owner"] + "/" + repo["name"]
    need(repo["url"] == expected)
    return expected


def git_origin(origin, repo, context):
    prefix = repo_url(repo) + "/blob/"
    need(type(origin) is str and origin.startswith(prefix), "provenance_error")
    parts = origin[len(prefix):].split("/", 1)
    need(len(parts) == 2, "provenance_error")
    commit, source = parts
    hexstr(commit, 40)
    need(commit in (context["base_commit_sha"], context["head_commit_sha"]), "provenance_error")
    path(source)
    return commit, source


def evidence_ref(value, nullable=False):
    if nullable and value is None:
        return
    string(value)
    need(re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_./#-]+)?",
                      value) is not None)


def provenance(value, repo, context, computed):
    fields = ("source_kind", "origin_ref", "retrieved_at_utc", "is_excerpt")
    obj(value, fields + (("git_blob_sha", "git_mode") if computed else ()))
    enum(value["source_kind"], ("git_object", "owner_supplied_file", "derived_summary"))
    utc(value["retrieved_at_utc"], True)
    need(type(value["is_excerpt"]) is bool)
    if value["source_kind"] == "git_object":
        git_origin(value["origin_ref"], repo, context)
        need(not value["is_excerpt"])
        if computed:
            hexstr(value["git_blob_sha"], 40)
            enum(value["git_mode"], ("100644", "100755"))
    else:
        evidence_ref(value["origin_ref"])
        if computed:
            need(value["git_blob_sha"] is None and value["git_mode"] is None)


def decisions(items):
    seen = set()
    for item in unique_ids(items, "decision_id"):
        obj(item, ("decision_id", "actor", "role", "decided_at_utc", "scope_ref",
                   "bound_head_sha", "kind", "status", "supersedes", "evidence_url"),
            ("review_id", "finding_id", "finding_disposition"))
        string(item["actor"])
        enum(item["role"], ("Product Owner", "Architect", "Developer", "Reviewer"))
        utc(item["decided_at_utc"])
        string(item["scope_ref"])
        hexstr(item["bound_head_sha"], 40, True)
        enum(item["kind"], ("scope", "architecture", "implementation", "review_disposition",
                            "merge_authorization", "retirement"))
        enum(item["status"], ("PROPOSED", "APPROVED", "REJECTED", "DEFERRED", "SUPERSEDED", "PENDING"))
        strings(item["supersedes"])
        need(len(set(item["supersedes"])) == len(item["supersedes"]))
        need(set(item["supersedes"]) <= seen)
        evidence_ref(item["evidence_url"], True)
        if item["status"] == "APPROVED":
            need(item["role"] == "Product Owner" and item["evidence_url"] is not None)
        if item["kind"] == "merge_authorization" and item["status"] == "APPROVED":
            need(item["bound_head_sha"] is not None)
        seen.add(item["decision_id"])


def reviews(items):
    for item in unique_ids(items, "review_id"):
        obj(item, ("review_id", "tool_or_surface", "model_identity", "model_identity_status",
                   "role", "reviewed_base_sha", "reviewed_head_sha", "execution_mode",
                   "verdict", "limitations", "findings"), ("input_refs", "access_mode", "reviewed_at_utc", "execution_refs", "independence_status"))
        string(item["tool_or_surface"])
        string(item["model_identity"])
        enum(item["model_identity_status"], ("verified", "reported", "unknown"))
        need((item["model_identity"] == "unknown") == (item["model_identity_status"] == "unknown"))
        enum(item["role"], ("Reviewer", "Architect"))
        hexstr(item["reviewed_base_sha"], 40)
        hexstr(item["reviewed_head_sha"], 40)
        enum(item["execution_mode"], ("independently_executed", "documentary_only", "mixed"))
        enum(item["verdict"], ("APPROVE", "APPROVE WITH CONDITIONS", "REQUEST CHANGES", "BLOCKED"))
        strings(item["limitations"])
        if "input_refs" in item:
            strings(item["input_refs"])
        if "access_mode" in item:
            enum(item["access_mode"], ("live_read_only", "supplied_package", "mixed", "unknown"))
        if "reviewed_at_utc" in item:
            utc(item["reviewed_at_utc"])
        if "independence_status" in item:
            enum(item["independence_status"], ("reported", "not_verified"))
        if "execution_refs" in item:
            strings(item["execution_refs"])
            need(bool(item["execution_refs"]) == (item["execution_mode"] != "documentary_only"))
        for finding in unique_ids(item["findings"], "finding_id"):
            obj(finding, ("finding_id", "severity", "file_path", "line_range", "summary",
                          "evidence_ref", "disposition"))
            enum(finding["severity"], ("CRITICAL", "HIGH", "MEDIUM", "LOW"))
            if finding["file_path"] is not None:
                path(finding["file_path"])
            for field in ("line_range", "evidence_ref"):
                string(finding[field], True)
            string(finding["summary"])
            enum(finding["disposition"], ("OPEN", "RESOLVED", "ACCEPTED_WITH_LIMITATIONS", "DEFERRED"))


def tests(items):
    for item in unique_ids(items, "case_id"):
        obj(item, ("case_id", "state", "execution_mode", "command_or_ref",
                   "executed_at_utc", "evidence_url", "notes"), ("head_sha",))
        enum(item["state"], ("PLANNED", "EXECUTED_PASS", "EXECUTED_FAIL", "SKIPPED", "NOT_VERIFIED"))
        enum(item["execution_mode"], ("automated_local", "automated_ci", "manual_owner", "documentary", "none"))
        utc(item["executed_at_utc"], True)
        string(item["command_or_ref"], True)
        evidence_ref(item["evidence_url"], True)
        string(item["notes"])
        if "head_sha" in item:
            hexstr(item["head_sha"], 40, True)
        if item["state"].startswith("EXECUTED_"):
            need(item["execution_mode"] != "none" and item["executed_at_utc"] is not None
                 and item["command_or_ref"] is not None)
        if item["state"] == "PLANNED":
            need(item["execution_mode"] == "none" and item["executed_at_utc"] is None)


def metadata(value):
    obj(value, ("schema_version", "framework_version", "package_id", "package_kind",
                "created_at_utc", "repository", "git_context", "scope", "decisions",
                "reviews", "test_evidence", "blockers", "limitations"))
    need(type(value["schema_version"]) is int and value["schema_version"] == 1)
    need(type(value["framework_version"]) is str and re.fullmatch(r"\d+\.\d+\.\d+", value["framework_version"]) is not None)
    ident(value["package_id"])
    need(value["package_kind"] == "full", "unsupported_package")
    utc(value["created_at_utc"])
    repo_url(value["repository"])
    context = obj(value["git_context"], ("base_commit_sha", "head_commit_sha", "expected_tree_sha",
                                        "local_verification_status", "verified_at_utc"))
    hexstr(context["base_commit_sha"], 40)
    hexstr(context["head_commit_sha"], 40, True)
    hexstr(context["expected_tree_sha"], 40, True)
    enum(context["local_verification_status"], ("MATCH", "MISMATCH", "NOT_VERIFIED"))
    utc(context["verified_at_utc"], True)
    need((context["local_verification_status"] == "NOT_VERIFIED") == (context["verified_at_utc"] is None))
    scope = obj(value["scope"], ("issue_or_pr_refs", "in_scope", "out_of_scope", "requirement_ids",
                                "stage", "next_permitted_action"))
    for ref in array(scope["issue_or_pr_refs"]):
        evidence_ref(ref)
    for field in ("in_scope", "out_of_scope", "requirement_ids"):
        strings(scope[field])
    enum(scope["stage"], ("proposed", "approved", "implemented", "tested", "merged"))
    string(scope["next_permitted_action"])
    decisions(value["decisions"])
    reviews(value["reviews"])
    tests(value["test_evidence"])
    for record in value["test_evidence"]:
        if record["executed_at_utc"] is not None:
            need(record["executed_at_utc"] <= value["created_at_utc"], "test_evidence_error")
    for blocker in unique_ids(value["blockers"], "blocker_id"):
        obj(blocker, ("blocker_id", "summary", "status", "owner_action_required"))
        string(blocker["summary"])
        enum(blocker["status"], ("OPEN", "RESOLVED"))
        need(type(blocker["owner_action_required"]) is bool)
    strings(value["limitations"])
    from .lifecycle import evaluate
    evaluate(value)
    return value


def entry(value, meta, computed):
    fields = ("path", "kind", "provenance")
    obj(value, fields + (("byte_length", "sha256") if computed else ()),
        () if computed else ("local_path",))
    path(value["path"])
    need(value["path"].casefold() != "manifest.json", "path_error")
    enum(value["kind"], ("git_blob", "evidence", "generated_brief", "governance_doc"))
    p = value["provenance"]
    provenance(p, meta["repository"], meta["git_context"], computed)
    git = p["source_kind"] == "git_object"
    need(git == (value["kind"] in ("git_blob", "governance_doc")))
    if not computed:
        need(("local_path" in value) != git)
        if not git:
            path(value["local_path"])
    else:
        need(type(value["byte_length"]) is int and 0 <= value["byte_length"] <= MAX_FILE, "limit_error")
        hexstr(value["sha256"], 64)


def entries(items, meta, computed):
    array(items)
    need(3 <= len(items) <= MAX_ENTRIES, "limit_error")
    for item in items:
        entry(item, meta, computed)
    inventory([item["path"] for item in items] + ["manifest.json"])
    by_path = {item["path"]: item for item in items}
    need("READ_ME_FIRST.txt" in by_path and by_path["READ_ME_FIRST.txt"]["kind"] == "generated_brief")
    for name in ("AGENTS.md", "HANDOVER.md"):
        item = by_path.get("baseline/" + name)
        need(item is not None and item["kind"] == "governance_doc", "provenance_error")
        commit, source = git_origin(item["provenance"]["origin_ref"], meta["repository"], meta["git_context"])
        need(commit == meta["git_context"]["base_commit_sha"] and source == name, "provenance_error")
    if computed:
        need(sum(item["byte_length"] for item in items) <= MAX_TOTAL, "limit_error")


def spec(value):
    obj(value, ("manifest", "sources"))
    metadata(value["manifest"])
    entries(value["sources"], value["manifest"], False)
    return value


def manifest(value):
    need(type(value) is dict and "payloads" in value)
    meta = {k: v for k, v in value.items() if k != "payloads"}
    metadata(meta)
    entries(value["payloads"], meta, True)
    need([item["path"] for item in value["payloads"]] == sorted(item["path"] for item in value["payloads"]))
    return value
