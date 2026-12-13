"""Inactive, read-only-evidence normalization for D1.

No collector, host command, namespace operation, or runtime authorization.
The caller supplies untrusted raw observation bytes; provenance is NOT proved.
Adapted from #26 at 0339ac4217c67b2bb4e9611e519c06a22ca58816.
Do not import or execute before separate PO authorization.
"""
from dataclasses import dataclass
from pathlib import PurePosixPath
import re

from d1_candidate import LIMITS, Observation, assess

SOURCE_COMMIT = '0339ac4217c67b2bb4e9611e519c06a22ca58816'
SOURCE_BLOB = '608afd4575ce896e1023a974376de635d4b18b6d'
PROPS = ('Id', 'Transient', 'ActiveState', 'MainPID', 'ControlGroup',
         'InvocationID', 'Delegate', 'DelegateControllers',
         'DelegateSubgroup', 'NoNewPrivileges')
REQUIRED = frozenset({'cpu', 'memory', 'pids'})
UNIT_RE = r'mllm-delegation-[0-9a-f]{16}\.service'
LIMIT_NAMES = ('cpu.max', 'memory.max', 'pids.max', 'memory.swap.max')
MAX_BYTES = 65536


def require(ok):
    if not ok:
        raise ValueError('NATIVE_EVIDENCE_BLOCKED')


def decode(raw):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES and b'\x00' not in raw)
    return raw.decode('ascii', 'strict')


def parse_properties(raw, unit, pid, cgroup):
    # #26 parse_properties: exact property inventory, manager identity and scope.
    require(type(unit) is str and re.fullmatch(UNIT_RE, unit) is not None)
    require(type(pid) is int and pid > 0)
    require(len(raw) <= 8192)
    values = {}
    for line in decode(raw).splitlines():
        key, sep, value = line.partition('=')
        require(sep and key in PROPS and key not in values)
        values[key] = value
    require(set(values) == set(PROPS))
    for k, v in {'Id': unit, 'Transient': 'yes', 'ActiveState': 'active',
                 'MainPID': str(pid), 'ControlGroup': cgroup, 'Delegate': 'yes',
                 'DelegateSubgroup': 'supervisor', 'NoNewPrivileges': 'yes'}.items():
        require(values[k] == v)
    controllers = values['DelegateControllers'].split()
    require(len(controllers) == len(REQUIRED) and set(controllers) == REQUIRED)
    require(re.fullmatch(r'[0-9a-f]{32}', values['InvocationID']) and
            int(values['InvocationID'], 16) != 0)
    return tuple((k, values[k]) for k in PROPS)


def own_path(raw, unit):
    # #26 own_path: unified cgroup path; reject aliases and traversal.
    entries = decode(raw).splitlines()
    require(len(entries) == 1 and entries[0].startswith('0::'))
    value = entries[0][3:]
    p = PurePosixPath(value)
    require(p.is_absolute() and '..' not in p.parts and
            p.parts[-2:] == (unit, 'supervisor') and str(p) == value)
    return p


def mount_ok(raw):
    # #26 mount_ok: single cgroup2 mount rooted at /, expected mountpoint.
    matches = []
    for line in decode(raw).splitlines():
        left, sep, right = line.partition(' - ')
        fields = left.split()
        if sep and right.split() and right.split()[0] == 'cgroup2' and len(fields) >= 6:
            if fields[3:5] == ['/', '/sys/fs/cgroup']:
                matches.append(fields)
    require(len(matches) == 1)
    return tuple(matches[0][:5])


def limits_ok(raw_values, exact=False):
    # #26 limits_ok: configuration ceilings, never enforcement.
    require(type(raw_values) is tuple and len(raw_values) == len(LIMIT_NAMES))
    values = tuple(decode(v).strip() for v in raw_values)
    require(re.fullmatch(r'[0-9]+ [0-9]+', values[0]) is not None)
    require(all(re.fullmatch(r'[0-9]+', v) is not None for v in values[1:]))
    q, period = map(int, values[0].split())
    mem, tasks, swap = map(int, values[1:])
    limit = (q, period, mem, tasks, swap)
    require(0 < q <= period and 0 < mem <= LIMITS[2] and
            0 < tasks <= LIMITS[3] and swap == 0)
    require(not exact or limit == LIMITS)
    return limit


def kernel_nnp(raw):
    lines = [line.partition(':')[2].strip() for line in decode(raw).splitlines()
             if line.startswith('NoNewPrivs:')]
    require(lines == ['1'])
    return True


def pid_set(raw):
    require(type(raw) is bytes and len(raw) <= MAX_BYTES)
    if raw in (b'', b'\n'):
        return frozenset()
    lines = decode(raw).splitlines()
    require(all(re.fullmatch(r'[1-9][0-9]*', line) for line in lines))
    values = tuple(map(int, lines))
    require(len(values) == len(set(values)))
    return frozenset(values)


def controller_set(raw):
    require(type(raw) is bytes and len(raw) <= MAX_BYTES)
    if raw in (b'', b'\n'):
        return frozenset()
    values = decode(raw).split()
    require(all(re.fullmatch(r'[a-z][a-z0-9_]*', v) for v in values))
    require(len(values) == len(set(values)))
    return frozenset(values)


@dataclass(frozen=True)
class BindingSample:
    run_id: str
    vm_id: str
    unit: str
    pid: int
    uid: int
    manager: bytes
    proc_cgroup: bytes
    mountinfo: bytes
    proc_status: bytes
    root_identity: tuple[int, int, int]  # dev, inode, uid from path stat
    fd_identity: tuple[int, int, int]    # independent fstat observation
    cgroup_type: bytes
    parent_procs: bytes
    supervisor_procs: bytes
    parent_limits: tuple[bytes, bytes, bytes, bytes]
    controllers: bytes
    subtree_control: bytes
    marker: str  # PRESENT_ONE or ABSENT (ENODATA only), per approved #26
    owned_subdirs: tuple[str, ...]
    root_access_observed: bool
    subtree_access_observed: bool
    canonical_path_observed: bool
    proc_start_ticks: int


def binding(sample):
    require(type(sample) is BindingSample)
    require(type(sample.uid) is int and sample.uid > 0)
    require(type(sample.proc_start_ticks) is int and sample.proc_start_ticks > 0)
    p = own_path(sample.proc_cgroup, sample.unit)
    properties = parse_properties(sample.manager, sample.unit, sample.pid, str(p.parent))
    mount = mount_ok(sample.mountinfo)
    require(kernel_nnp(sample.proc_status))
    for ident in (sample.root_identity, sample.fd_identity):
        require(type(ident) is tuple and len(ident) == 3 and
                all(type(v) is int and v >= 0 for v in ident) and ident[1] > 0)
    require(sample.root_identity == sample.fd_identity and sample.fd_identity[2] == sample.uid)
    require(decode(sample.cgroup_type).strip() == 'domain')
    require(not pid_set(sample.parent_procs))
    require(pid_set(sample.supervisor_procs) == {sample.pid})
    limits = limits_ok(sample.parent_limits)
    controllers = controller_set(sample.controllers)
    subtree = controller_set(sample.subtree_control)
    require(REQUIRED <= controllers and subtree <= controllers)
    require(sample.marker in ('PRESENT_ONE', 'ABSENT'))
    require(type(sample.owned_subdirs) is tuple and
            sample.owned_subdirs == ('supervisor',))
    require(sample.root_access_observed is True and sample.subtree_access_observed is True and
            sample.canonical_path_observed is True)
    return (sample.run_id, sample.vm_id, sample.unit, sample.pid, sample.uid,
            sample.proc_start_ticks, properties, mount, sample.fd_identity,
            limits, controllers, subtree, sample.marker)


@dataclass(frozen=True)
class EmptyChildSample:
    run_id: str
    vm_id: str
    unit: str
    child_identity: tuple[int, int, int]
    child_fd_identity: tuple[int, int, int]
    cgroup_type: bytes
    child_procs: bytes
    limits: tuple[bytes, bytes, bytes, bytes]
    parent_subtree_control: bytes


def inspect_empty_fixture(before, child, after):
    """Reuses #26 empty-fixture criteria; never attests an integrated held child.

    Return only a non-admissible structural receipt. Missing raw acquisition,
    actual ownership, authority, child removal and manager collection remain
    unproved. Never translate this historical pattern to Stage.SUPERVISOR PASS.
    """
    first, last = binding(before), binding(after)
    require(first == last)
    require(type(child) is EmptyChildSample)
    require((child.run_id, child.vm_id, child.unit) == (before.run_id, before.vm_id, before.unit))
    for ident in (child.child_identity, child.child_fd_identity):
        require(type(ident) is tuple and len(ident) == 3 and
                all(type(v) is int and v >= 0 for v in ident) and ident[1] > 0)
    require(child.child_identity == child.child_fd_identity and
            child.child_identity[2] == before.uid and child.child_identity != before.root_identity)
    require(decode(child.cgroup_type).strip() == 'domain' and not pid_set(child.child_procs))
    require(limits_ok(child.limits, exact=True) == LIMITS)
    require(controller_set(child.parent_subtree_control) ==
            (controller_set(before.subtree_control) | REQUIRED))
    return {'state': 'BLOCKED', 'structural_empty_fixture_match': True,
            'membership_verified': False, 'enforcement_verified': False,
            'unit_cleanup_verified': False, 'runtime_authorized': False,
            'release_authorized': False}


def assess_with_native_fixture(observations, before, child, after):
    """Add raw-fixture review to the existing decision core without promotion.

    No flag injection: the legacy core remains unchanged and cannot accept a
    native fixture as a replacement for integrated observations. This module
    contains no acquisition adapter or execution path.
    """
    require(type(observations) is tuple and len(observations) > 0)
    require(all(type(item) is Observation and
                (item.run_id, item.vm_id) == (before.run_id, before.vm_id)
                for item in observations))
    receipt = inspect_empty_fixture(before, child, after)
    decision = assess(observations)
    return decision, receipt
