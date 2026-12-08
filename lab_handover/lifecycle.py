"""Pure documentary lifecycle checks. No record is execution authority."""
from . import models as m

DISPOSITIONS = ("RESOLVED", "ACCEPTED_WITH_LIMITATIONS", "DEFERRED")


def evaluate(meta):
    decisions, reviews = meta["decisions"], meta["reviews"]
    head = meta["git_context"]["head_commit_sha"]
    base = meta["git_context"]["base_commit_sha"]
    by_id, superseded, active = {}, set(), {}
    findings = {(r["review_id"], f["finding_id"]): (r, f)
                for r in reviews for f in r["findings"]}
    previous_time = ""
    for record in decisions:
        did = record["decision_id"]
        stamp = record["decided_at_utc"]
        m.need(previous_time <= stamp <= meta["created_at_utc"], "decision_error")
        previous_time = stamp
        key = (record["kind"], record["scope_ref"], record["bound_head_sha"])
        if record["kind"] == "review_disposition":
            rid, fid, disposition = (record.get(k) for k in
                                    ("review_id", "finding_id", "finding_disposition"))
            m.ident(rid)
            m.ident(fid)
            m.enum(disposition, DISPOSITIONS)
            m.need((rid, fid) in findings, "decision_error")
            review, _ = findings[(rid, fid)]
            m.need(record["bound_head_sha"] == review["reviewed_head_sha"], "decision_error")
            if "reviewed_at_utc" in review:
                m.need(stamp >= review["reviewed_at_utc"], "decision_error")
            key = ("review_disposition", rid, fid)
        else:
            m.need(not any(k in record for k in ("review_id", "finding_id", "finding_disposition")),
                   "decision_error")
        for old_id in record["supersedes"]:
            old, old_key = by_id[old_id]
            m.need(old_id not in superseded, "decision_error")
            m.need(old["kind"] == record["kind"] and old["scope_ref"] == record["scope_ref"],
                   "decision_error")
            if old["role"] == "Product Owner":
                m.need(record["role"] == "Product Owner" and record["evidence_url"] is not None,
                       "decision_error")
            if record["kind"] == "review_disposition":
                m.need(old_key == key, "decision_error")
            superseded.add(old_id)
            if active.get(old_key) == old_id:
                del active[old_key]
        if record["status"] in ("APPROVED", "REJECTED", "DEFERRED"):
            # A second effective disposition for the same key requires explicit supersession.
            m.need(key not in active, "decision_error")
            active[key] = did
        by_id[did] = record, key

    decision_status = {}
    for did, (record, key) in by_id.items():
        state = record["status"]
        if did in superseded:
            state = "SUPERSEDED"
        elif state == "APPROVED" and record["bound_head_sha"] is not None and record["bound_head_sha"] != head:
            state = "STALE_HEAD"
        decision_status[did] = state

    review_status = {}
    for review in reviews:
        rid = review["review_id"]
        if "reviewed_at_utc" in review:
            m.need(review["reviewed_at_utc"] <= meta["created_at_utc"], "review_error")
        dispositions = {}
        for finding in review["findings"]:
            fid = finding["finding_id"]
            did = active.get(("review_disposition", rid, fid))
            decision = by_id[did][0] if did else None
            accepted = bool(decision and decision["role"] == "Product Owner" and
                            decision["status"] == "APPROVED")
            dispositions[fid] = {"reported": finding["disposition"],
                                 "owner_disposition": decision["finding_disposition"] if accepted else "NOT_VERIFIED",
                                 "decision_id": did if accepted else None}
        review_status[rid] = {"head_status": "CURRENT_HEAD" if
                              review["reviewed_head_sha"] == head and review["reviewed_base_sha"] == base
                              else "HISTORICAL",
                              "verdict": review["verdict"], "execution_mode": review["execution_mode"],
                              "model_identity_status": review["model_identity_status"],
                              "independence": "NOT_VERIFIED", "findings": dispositions}
    return {"decisions": decision_status, "reviews": review_status,
            "execution_authority": "NONE"}


def transition(parent, target):
    """History may only be extended in a chain; old bytes remain immutable."""
    m.need(parent["repository"] == target["repository"] and
           parent["git_context"]["base_commit_sha"] == target["git_context"]["base_commit_sha"] and
           parent["scope"]["issue_or_pr_refs"] == target["scope"]["issue_or_pr_refs"],
           "chain_error")
    m.need(parent["created_at_utc"] <= target["created_at_utc"], "chain_error")
    for field in ("decisions", "reviews", "test_evidence"):
        old, new = parent[field], target[field]
        m.need(len(new) >= len(old) and new[:len(old)] == old, "history_error")
    head = target["git_context"]["head_commit_sha"]
    for record in target["decisions"][len(parent["decisions"]):]:
        m.need(record["decided_at_utc"] >= parent["created_at_utc"], "history_error")
        if record["kind"] == "merge_authorization" and record["status"] == "APPROVED":
            m.need(head is not None and record["bound_head_sha"] == head, "stale_approval")
    for review in target["reviews"][len(parent["reviews"]):]:
        m.need(all(k in review for k in ("access_mode", "input_refs", "reviewed_at_utc",
                                        "execution_refs", "independence_status")), "review_error")
        m.need(bool(review["input_refs"]) and review["reviewed_at_utc"] >= parent["created_at_utc"],
               "review_error")
        m.need(review["reviewed_base_sha"] == target["git_context"]["base_commit_sha"], "review_error")
    evaluate(target)
