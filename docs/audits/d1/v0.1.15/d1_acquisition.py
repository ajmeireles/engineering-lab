"""Inactive D1 bounded acquisition adapter for borrowed read-only descriptors.
No path opening, subprocess, namespace, migration, writes, release, or dispatch.
Inputs are untrusted; fstat and hashes do not authenticate their provenance.
Do not import or call until the PO separately authorizes the relevant operation.
"""
from dataclasses import dataclass
from hashlib import sha256
import fcntl
import json
import os
import stat
from d1_candidate import BASELINE

MAX_FIELD = 65536
MAX_PHASE = 1048576
ZERO = '0' * 64
ORDER = ('before', 'empty', 'held', 'after', 'manager_absence')
LIMITS = ('cpu.max', 'memory.max', 'pids.max', 'memory.swap.max')
BIND = ('proc_cgroup', 'mountinfo', 'proc_status', 'cgroup_type', 'parent_procs',
        'supervisor_procs', 'controllers', 'subtree_control') + tuple('parent_limits.'+n for n in LIMITS)
FIELDS = {
    'before': BIND,
    'empty': ('cgroup_type', 'child_procs', 'parent_subtree_control') + tuple('limits.'+n for n in LIMITS),
    'held': ('uid_map', 'gid_map', 'subuid', 'subgid', 'outer_status', 'inner_status',
             'outer_cgroup', 'child_procs') + tuple('child_limits.'+n for n in LIMITS),
    'after': BIND,
    'manager_absence': (),
}
MANAGER = ('before', 'after', 'manager_absence')


def require(ok):
    if not ok:
        raise ValueError('ACQUISITION_BLOCKED')


def identity(value):
    return type(value) is str and 0 < len(value) <= 128 and all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in value)


def digest(value):
    return type(value) is str and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


@dataclass(frozen=True)
class BorrowedFD:
    field: str
    fd: int
    expected_identity: tuple[int, int, int]  # externally observed dev/inode/uid, not a trust root


@dataclass(frozen=True)
class RawField:
    name: str
    source_kind: str
    identity: tuple[int, int, int] | None
    data: bytes  # local memory only; never included in public receipt


@dataclass(frozen=True)
class PhaseCapture:
    run_id: str
    vm_id: str
    phase: str
    previous_sha256: str
    fields: tuple[RawField, ...]
    sha256: str


def _fd_identity(st):
    require(stat.S_ISREG(st.st_mode))
    return (st.st_dev, st.st_ino, st.st_uid)


def validate_binding(binding):
    require(type(binding) is BorrowedFD and type(binding.field) is str and
            type(binding.fd) is int and binding.fd >= 3)
    require(type(binding.expected_identity) is tuple and len(binding.expected_identity)==3 and
            all(type(x) is int and x>=0 for x in binding.expected_identity) and binding.expected_identity[1]>0)


def read_borrowed(binding):
    """One bounded positional read plus EOF check. Caller owns descriptor and lifetime.
    Caller must independently authorize and verify target origin, hold FD lifetime
    exclusive and impose an external deadline; pread on a pseudo-file may block.
    This adapter neither opens nor closes a caller's descriptor.
    """
    validate_binding(binding)
    flags = fcntl.fcntl(binding.fd, fcntl.F_GETFL)
    require(flags & os.O_ACCMODE == os.O_RDONLY and not flags & getattr(os, 'O_PATH', 0))
    first = _fd_identity(os.fstat(binding.fd))
    require(first == binding.expected_identity)
    data = os.pread(binding.fd, MAX_FIELD + 1, 0)
    require(type(data) is bytes and len(data) <= MAX_FIELD)
    require(os.pread(binding.fd, 1, len(data)) == b'')
    require(_fd_identity(os.fstat(binding.fd)) == first and fcntl.fcntl(binding.fd, fcntl.F_GETFL) == flags)
    return RawField(binding.field, 'BORROWED_READONLY_FD', first, data)


def capture_hash(run_id, vm_id, phase, previous, fields):
    require(identity(run_id) and identity(vm_id) and type(phase) is str and phase in ORDER and digest(previous))
    require(type(fields) is tuple and all(type(f) is RawField for f in fields))
    names = FIELDS[phase] + (('manager',) if phase in MANAGER else ())
    require(tuple(f.name for f in fields) == names)
    total = 0
    rows = []
    for f in fields:
        require(type(f.data) is bytes and len(f.data) <= MAX_FIELD)
        total += len(f.data)
        if f.name == 'manager':
            require(f.source_kind == 'CALLER_CAPTURE_UNAUTHENTICATED' and f.identity is None and 0 < len(f.data) <= 8192)
        else:
            require(f.source_kind == 'BORROWED_READONLY_FD' and type(f.identity) is tuple and len(f.identity)==3 and
                    all(type(x) is int and x>=0 for x in f.identity) and f.identity[1]>0)
        rows.append((f.name, f.source_kind, f.identity, len(f.data), sha256(f.data).hexdigest()))
    require(total <= MAX_PHASE)
    envelope = ('MLLM_D1_CAPTURE_0.1.0', BASELINE, run_id, vm_id, phase, previous, rows)
    return sha256(json.dumps(envelope, ensure_ascii=True, separators=(',', ':')).encode('ascii')).hexdigest()


def capture_phase(run_id, vm_id, phase, previous, bindings, manager=None):
    """Future read-only adapter; not an authorization or evidence of source authority."""
    require(identity(run_id) and identity(vm_id) and type(phase) is str and phase in ORDER and digest(previous))
    require(type(bindings) is tuple and all(type(b) is BorrowedFD for b in bindings))
    require(tuple(b.field for b in bindings) == FIELDS[phase])
    for binding in bindings:
        validate_binding(binding)
    require(len({b.fd for b in bindings}) == len(bindings))
    require((phase in MANAGER and type(manager) is bytes and 0 < len(manager) <= 8192) or
            (phase not in MANAGER and manager is None))
    fields = tuple(read_borrowed(b) for b in bindings)
    if phase in MANAGER:
        fields += (RawField('manager', 'CALLER_CAPTURE_UNAUTHENTICATED', None, manager),)
    h = capture_hash(run_id, vm_id, phase, previous, fields)
    return PhaseCapture(run_id, vm_id, phase, previous, fields, h)


def verify_chain(captures):
    require(type(captures) is tuple and len(captures) == len(ORDER))
    require(all(type(c) is PhaseCapture for c in captures))
    run_id, vm_id = captures[0].run_id, captures[0].vm_id
    previous = ZERO
    for phase, capture in zip(ORDER, captures):
        require((capture.run_id, capture.vm_id, capture.phase, capture.previous_sha256) == (run_id, vm_id, phase, previous))
        require(capture.sha256 == capture_hash(run_id, vm_id, phase, previous, capture.fields))
        previous = capture.sha256
    return previous
