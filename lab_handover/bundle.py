"""Full TXT/ZIP packages and separate verification receipts (D3)."""
import io
import os
from pathlib import Path
import shutil
import stat
import struct
import tempfile
import zipfile

from . import framing
from . import models as m
from .snapshot import Git, collect, read_regular, text_bytes

ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def zip_encode(payloads):
    framing.limits(payloads)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_STORED, allowZip64=False) as archive:
        for name in framing.order(payloads):
            data = text_bytes(payloads[name])
            info = zipfile.ZipInfo(name, ZIP_TIME)
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.compress_type = zipfile.ZIP_STORED
            archive.writestr(info, data)
    raw = stream.getvalue()
    m.need(len(raw) <= m.MAX_CONTAINER, "limit_error")
    return raw


def zip_decode(raw):
    m.need(len(raw) <= m.MAX_CONTAINER, "limit_error")
    try:
        payloads, total = {}, 0
        with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
            infos = archive.infolist()
            m.need(4 <= len(infos) <= m.MAX_ENTRIES + 1, "limit_error")
            m.inventory([info.orig_filename for info in infos])
            for info in infos:
                name = info.filename
                m.need(name == info.orig_filename and not info.is_dir()
                       and stat.S_ISREG(info.external_attr >> 16), "path_error")
                m.need(info.compress_type == zipfile.ZIP_STORED and not (info.flag_bits & 1),
                       "zip_error")
                m.need(0 <= info.file_size <= m.MAX_FILE and info.compress_size == info.file_size,
                       "limit_error")
                if name != "manifest.json":
                    total += info.file_size
                    m.need(total <= m.MAX_TOTAL, "limit_error")
                with archive.open(info, "r") as stream:
                    value = stream.read(info.file_size + 1)
                m.need(len(value) == info.file_size, "integrity_error")
                payloads[name] = text_bytes(value)
        framing.limits(payloads)
        # Exact reconstruction also excludes comments, extra fields, trailing bytes,
        # alternate metadata, central-directory anomalies and noncanonical order.
        m.need(zip_encode(payloads) == raw, "zip_error")
        return payloads
    except (zipfile.BadZipFile, zipfile.LargeZipFile, OSError, RuntimeError,
            NotImplementedError, ValueError, UnicodeError, EOFError, struct.error, OverflowError) as exc:
        if isinstance(exc, m.Invalid):
            raise
        raise m.Invalid("zip_error") from None


def check_payloads(payloads):
    framing.limits(payloads)
    m.need("manifest.json" in payloads, "integrity_error")
    manifest_raw = payloads["manifest.json"]
    manifest = m.manifest(m.parse(manifest_raw))
    m.need(m.canonical(manifest) == manifest_raw, "integrity_error")
    m.need(set(payloads) == {"manifest.json"} | {e["path"] for e in manifest["payloads"]},
           "integrity_error")
    for entry in manifest["payloads"]:
        raw = payloads[entry["path"]]
        m.need(len(raw) == entry["byte_length"] and m.sha256(raw) == entry["sha256"],
               "integrity_error")
        if entry["provenance"]["source_kind"] == "git_object":
            m.need(m.blob_sha(raw) == entry["provenance"]["git_blob_sha"], "integrity_error")
    return manifest


def verify_data(raw, repo=None, require_git=False):
    if raw.startswith(framing.MAGIC):
        payloads = framing.decode(raw)
    elif raw.startswith(b"PK\x03\x04"):
        payloads = zip_decode(raw)
    else:
        raise m.Invalid("format_error")
    manifest = check_payloads(payloads)
    status = "NOT_VERIFIED"
    if repo is not None:
        git = Git(repo, manifest["repository"], manifest["git_context"])
        for entry in manifest["payloads"]:
            p = entry["provenance"]
            if p["source_kind"] == "git_object":
                value, sha, mode = git.blob(p["origin_ref"])
                m.need(value == payloads[entry["path"]] and sha == p["git_blob_sha"]
                       and mode == p["git_mode"], "provenance_error")
        status = "MATCH"
    else:
        m.need(not require_git, "provenance_error")
    # Never trust a status embedded by the package as today's verification.
    return {"integrity": "PASS", "git_provenance": status,
            "remote_provenance": "NOT_VERIFIED", "authority": "DOCUMENTARY_ONLY",
            "manifest_sha256": m.sha256(payloads["manifest.json"]),
            "payload_count": len(manifest["payloads"])}


def destination(output, git):
    original = Path(output)
    m.need(not os.path.lexists(original), "destination_error")
    parent = original.parent.resolve(strict=True)
    m.need(parent.is_dir(), "destination_error")
    target = parent / original.name
    m.need(not os.path.lexists(target) and not target.is_relative_to(git.root),
           "destination_error")
    m.need(not any(part.casefold() == ".git" for part in target.parts),
           "destination_error")
    # Do not publish inside another normal worktree, either.
    m.need(not any(os.path.lexists(p / ".git") for p in (parent, *parent.parents)),
           "destination_error")
    return target


def build(spec_path, repo, output):
    spec_path = Path(spec_path)
    spec = m.spec(m.parse(read_regular(spec_path)))
    meta = spec["manifest"]
    git = Git(repo, meta["repository"], meta["git_context"])
    target = destination(output, git)
    manifest, payloads = collect(spec, git, spec_path.parent)
    payloads["manifest.json"] = m.canonical(manifest)
    txt, zip_bytes = framing.encode(payloads), zip_encode(payloads)
    m.need(framing.decode(txt) == zip_decode(zip_bytes) == payloads, "integrity_error")
    check_payloads(payloads)
    receipt = {"integrity": "PASS", "git_provenance": "MATCH", "remote_provenance": "NOT_VERIFIED",
               "authority": "DOCUMENTARY_ONLY", "manifest_sha256": m.sha256(payloads["manifest.json"]),
               "payload_count": len(manifest["payloads"]),
               "files": {"handover.txt": m.sha256(txt), "handover.zip": m.sha256(zip_bytes)}}
    stage = Path(tempfile.mkdtemp(prefix=".lab-handover-", dir=target.parent))
    try:
        for name, data in (("handover.txt", txt), ("handover.zip", zip_bytes),
                           ("receipt.json", m.canonical(receipt))):
            (stage / name).write_bytes(data)
            m.need(read_regular(stage / name, m.MAX_CONTAINER) == data, "io_error")
        m.need(not os.path.lexists(target), "destination_error")
        # Trusted, nonconcurrently modified destination parent is required.
        os.rename(stage, target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return receipt
