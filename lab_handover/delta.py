"""Bounded full-root/delta-chain reconstruction, offline and read-only."""
from pathlib import Path

from . import bundle, framing, lifecycle, models as m
from .snapshot import Git, collect, read_regular

MAX_CHAIN = 32


def index(manifest):
    return {entry["path"]: entry for entry in manifest["payloads"]}


def digest(entry):
    return m.sha256(m.canonical(entry)) if entry is not None else None


def changes(parent, target):
    old, new = index(parent), index(target)
    result = {"added": [], "modified": [], "deleted": []}
    for path in sorted(set(old) | set(new)):
        before, after = old.get(path), new.get(path)
        if before == after:
            continue
        category = "added" if before is None else "deleted" if after is None else "modified"
        result[category].append({"path": path,
                                 "prior_sha256": before["sha256"] if before else None,
                                 "new_sha256": after["sha256"] if after else None,
                                 "prior_entry_sha256": digest(before),
                                 "new_entry_sha256": digest(after)})
    return result


def target_manifest(raw):
    value = m.parse(raw)
    m.need(type(value) is dict and value.get("package_kind") == "delta" and "delta" in value,
           "chain_error")
    m.need(m.canonical(value) == raw, "integrity_error")
    info = m.obj(value["delta"], ("parent_package_id", "parent_manifest_sha256", "parent_head_sha",
                                  "target_head_sha", "sequence_number", "added", "modified", "deleted",
                                  "resulting_inventory"))
    m.ident(info["parent_package_id"])
    m.hexstr(info["parent_manifest_sha256"], 64)
    m.hexstr(info["parent_head_sha"], 40)
    m.hexstr(info["target_head_sha"], 40)
    m.need(type(info["sequence_number"]) is int and 1 <= info["sequence_number"] <= MAX_CHAIN,
           "chain_error")
    for category in ("added", "modified", "deleted"):
        for record in m.array(info[category]):
            m.obj(record, ("path", "prior_sha256", "new_sha256", "prior_entry_sha256", "new_entry_sha256"))
            m.path(record["path"])
            for field in ("prior_sha256", "new_sha256", "prior_entry_sha256", "new_entry_sha256"):
                m.hexstr(record[field], 64, True)
    paths = [record["path"] for kind in ("added", "modified", "deleted") for record in info[kind]]
    m.need(len(paths) == len(set(paths)), "chain_error")
    for record in m.array(info["resulting_inventory"]):
        m.obj(record, ("path", "sha256", "byte_length"))
        m.path(record["path"])
        m.hexstr(record["sha256"], 64)
        m.need(type(record["byte_length"]) is int and 0 <= record["byte_length"] <= m.MAX_FILE)
    target = {key: val for key, val in value.items() if key != "delta"}
    target["package_kind"] = "full"
    m.manifest(target)
    return target, info


def inventory(manifest):
    return [{key: entry[key] for key in ("path", "sha256", "byte_length")}
            for entry in manifest["payloads"]]


def root_state(payloads, repo):
    meta = bundle.check_payloads(payloads)
    if repo is not None:
        bundle.verify_git(meta, payloads, repo)
    return {"manifest": meta, "payloads": payloads, "digest": m.sha256(payloads["manifest.json"]),
            "sequence": 0, "package_ids": {meta["package_id"]},
            "heads": {meta["git_context"]["head_commit_sha"]}}


def apply(state, payloads, repo=None):
    m.need("manifest.json" in payloads, "chain_error")
    raw = payloads["manifest.json"]
    target, info = target_manifest(raw)
    previous = state["manifest"]
    prior_head = previous["git_context"]["head_commit_sha"]
    head = target["git_context"]["head_commit_sha"]
    m.need(info["parent_package_id"] == previous["package_id"] and
           info["parent_manifest_sha256"] == state["digest"] and
           info["parent_head_sha"] == prior_head and info["target_head_sha"] == head and
           info["sequence_number"] == state["sequence"] + 1 <= MAX_CHAIN, "chain_error")
    m.need(target["package_id"] not in state["package_ids"], "chain_error")
    m.need(head == prior_head or head not in state["heads"], "chain_error")
    lifecycle.transition(previous, target)
    expected = changes(previous, target)
    m.need(all(info[key] == expected[key] for key in expected), "chain_error")
    m.need(info["resulting_inventory"] == inventory(target), "chain_error")
    changed = {record["path"] for kind in ("added", "modified") for record in expected[kind]}
    removed = {record["path"] for record in expected["deleted"]}
    m.need(set(payloads) == changed | {"manifest.json"}, "integrity_error")
    reconstructed = {path: raw for path, raw in state["payloads"].items()
                     if path not in removed and path not in changed and path != "manifest.json"}
    reconstructed.update({path: payloads[path] for path in changed})
    reconstructed["manifest.json"] = m.canonical(target)
    bundle.check_payloads(reconstructed)
    if repo is not None:
        bundle.verify_git(target, reconstructed, repo)
    return {"manifest": target, "payloads": reconstructed, "digest": m.sha256(raw),
            "sequence": info["sequence_number"], "package_ids": state["package_ids"] | {target["package_id"]},
            "heads": state["heads"] | {head}}


def resolve(raw, parents=(), repo=None, require_git=False):
    m.need(repo is not None or not require_git, "provenance_error")
    state = None
    for pos, parent_raw in enumerate(parents):
        m.need(pos < MAX_CHAIN, "chain_error")
        payloads = bundle.unpack(parent_raw)
        if pos == 0:
            m.need(not framing.is_delta(payloads), "chain_error")
            state = root_state(payloads, repo)
        else:
            m.need(framing.is_delta(payloads), "chain_error")
            state = apply(state, payloads, repo)
    payloads = bundle.unpack(raw)
    if framing.is_delta(payloads):
        m.need(state is not None, "chain_error")
        return apply(state, payloads, repo)
    m.need(state is None, "chain_error")
    return root_state(payloads, repo)


def receipt(state, git_verified):
    meta = state["manifest"]
    return {"integrity": "PASS", "git_provenance": "MATCH" if git_verified else "NOT_VERIFIED",
            "remote_provenance": "NOT_VERIFIED", "authority": "DOCUMENTARY_ONLY",
            "manifest_sha256": state["digest"], "payload_count": len(meta["payloads"]),
            "chain_depth": state["sequence"], "package_id": meta["package_id"],
            "lifecycle": lifecycle.evaluate(meta)}


def make_delta(state, target, full_payloads):
    prior = state["manifest"]
    m.need(state["sequence"] < MAX_CHAIN, "chain_error")
    info = {"parent_package_id": prior["package_id"], "parent_manifest_sha256": state["digest"],
            "parent_head_sha": prior["git_context"]["head_commit_sha"],
            "target_head_sha": target["git_context"]["head_commit_sha"],
            "sequence_number": state["sequence"] + 1, "resulting_inventory": inventory(target)}
    info.update(changes(prior, target))
    meta = dict(target, package_kind="delta", delta=info)
    selected = {record["path"]: full_payloads[record["path"]]
                for kind in ("added", "modified") for record in info[kind]}
    selected["manifest.json"] = m.canonical(meta)
    return selected


def build_delta(spec_path, repo, output, parents):
    m.need(1 <= len(parents) <= MAX_CHAIN, "chain_error")
    state = resolve(read_regular(parents[-1], m.MAX_CONTAINER),
                    (read_regular(path, m.MAX_CONTAINER) for path in parents[:-1]), repo, True)
    spec_path = Path(spec_path)
    spec = m.spec(m.parse(read_regular(spec_path)))
    meta = spec["manifest"]
    git = Git(repo, meta["repository"], meta["git_context"])
    destination = bundle.destination(output, git)
    target, full_payloads = collect(spec, git, spec_path.parent)
    selected = make_delta(state, target, full_payloads)
    verified = apply(state, selected, repo)
    m.need(verified["manifest"] == target and
           verified["payloads"] == dict(full_payloads, **{"manifest.json": m.canonical(target)}),
           "integrity_error")
    return bundle.publish(selected, destination, receipt(verified, True))
