"""Shared data contracts and standalone pure parser, no acquisition or authority.
The parser and its denial predicate are retained byte-for-byte from the pinned
standalone proc worker; that worker cannot import siblings under its -I/-S
launch contract. Keep both definitions structurally identical. Never import or
execute this candidate before separate PO authorization.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Result:
    state: str
    code: str
    worker_reaped: bool = False
    structural_rows: tuple = ()  # internal only; never publish raw bytes
    source_authenticated: bool = False
    runtime_authorized: bool = False
    release_authorized: bool = False
    retry_authorized: bool = False


@dataclass(frozen=True)
class CgroupSnapshot:
    path: str
    process_key: tuple
    process_directory: tuple
    mount_namespace: tuple
    mount_identity: tuple
    parent_identity: tuple
    parent_path_identity: tuple
    supervisor_identity: tuple
    child_identity: tuple | None
    child_path_identity: tuple | None
    subdirs: tuple
    marker: str
    proc_before: tuple
    proc_after: tuple
    parent_rows: tuple
    supervisor_row: tuple
    child_rows: tuple
    start_ns: int
    end_ns: int
    phase: str
    unit: str


def require(ok):
    if not ok:
        raise ValueError('PROC_CAPTURE_BLOCKED')


def process_identity(raw):
    # /proc/PID/stat: comm can contain spaces and parentheses.
    text = raw.decode('ascii', 'strict').rstrip('\n')
    prefix, sep, suffix = text.rpartition(') ')
    require(sep and ' (' in prefix)
    pid_text, _, _comm = prefix.partition(' (')
    fields = suffix.split()
    require(pid_text.isdecimal() and len(fields) >= 20)
    require(fields[1].isdecimal() and fields[19].isdecimal())
    return int(pid_text), int(fields[1]), int(fields[19])
