"""Deterministic TXT byte frames; delimiters are not payload scanners."""
import io

from . import models as m
from .snapshot import text_bytes

MAGIC = b"LAB_HANDOVER_TXT_V1\n"
START = b"BEGIN_SECTION "
END = b"\nEND_SECTION\n"
FINAL = b"END_PACKAGE "
FIRST = ("READ_ME_FIRST.txt", "baseline/AGENTS.md", "baseline/HANDOVER.md", "manifest.json")


def is_delta(payloads):
    raw = payloads.get("manifest.json")
    if raw is None:
        return False
    value = m.parse(raw)
    return type(value) is dict and value.get("package_kind") == "delta"


def order(payloads):
    if is_delta(payloads):
        first = ["manifest.json"]
        first.extend(name for name in FIRST[:-1] if name in payloads)
        return first + sorted(set(payloads) - set(first))
    m.need(all(name in payloads for name in FIRST), "integrity_error")
    return list(FIRST) + sorted(set(payloads) - set(FIRST))


def limits(payloads):
    m.need((1 if is_delta(payloads) else 4) <= len(payloads) <= m.MAX_ENTRIES + 1, "limit_error")
    m.inventory(payloads)
    m.need(all(len(raw) <= m.MAX_FILE for raw in payloads.values()), "limit_error")
    m.need(sum(len(raw) for name, raw in payloads.items() if name != "manifest.json")
           <= m.MAX_TOTAL, "limit_error")


def encode(payloads):
    limits(payloads)
    parts = [MAGIC]
    for name in order(payloads):
        raw = text_bytes(payloads[name])
        header = START + m.canonical({"path": name, "byte_length": len(raw), "sha256": m.sha256(raw)})
        m.need(len(header) <= m.MAX_FIELD, "limit_error")
        parts.extend((header, raw, END))
    parts.append(FINAL + str(len(payloads)).encode("ascii") + b"\n")
    result = b"".join(parts)
    m.need(len(result) <= m.MAX_CONTAINER, "limit_error")
    return result


def decode(raw):
    m.need(len(raw) <= m.MAX_CONTAINER, "limit_error")
    stream = io.BytesIO(raw)
    m.need(stream.readline(len(MAGIC) + 1) == MAGIC, "framing_error")
    payloads, total = {}, 0
    while True:
        line = stream.readline(m.MAX_FIELD + 1)
        m.need(0 < len(line) <= m.MAX_FIELD, "framing_error")
        if line.startswith(FINAL):
            m.need(line == FINAL + str(len(payloads)).encode("ascii") + b"\n", "framing_error")
            m.need(stream.read(1) == b"", "framing_error")
            break
        m.need(line.startswith(START) and len(payloads) < m.MAX_ENTRIES + 1, "framing_error")
        encoded = line[len(START):]
        header = m.obj(m.parse(encoded), ("path", "byte_length", "sha256"))
        m.need(encoded == m.canonical(header), "framing_error")
        name, size, digest = header["path"], header["byte_length"], header["sha256"]
        m.path(name)
        m.hexstr(digest, 64)
        m.need(type(size) is int and 0 <= size <= m.MAX_FILE, "limit_error")
        m.need(name not in payloads, "path_error")
        if name != "manifest.json":
            total += size
            m.need(total <= m.MAX_TOTAL, "limit_error")
        value = stream.read(size)
        m.need(len(value) == size and stream.read(len(END)) == END, "framing_error")
        m.need(m.sha256(value) == digest, "integrity_error")
        payloads[name] = text_bytes(value)
    limits(payloads)
    m.need(list(payloads) == order(payloads), "framing_error")
    return payloads
