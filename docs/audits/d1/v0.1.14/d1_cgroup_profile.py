"""Inactive cgroup/manager evidence profile contract. No host acquisition or authority.
Reuses the native #26 predicates. All observations remain externally supplied.
No import or execution without separate PO authorization.
"""
from dataclasses import dataclass
from hashlib import sha256
from d1_native_evidence import (BindingSample, EmptyChildSample, binding,
    inspect_empty_fixture, require)
from d1_held_evidence import inspect_manager_absence

ENABLED = False
MAX_FIELD = 65536
MAX_MANAGER = 8192
PARENT_FIELDS = ('cgroup.type', 'cgroup.procs', 'cgroup.controllers',
                 'cgroup.subtree_control', 'cpu.max', 'memory.max',
                 'pids.max', 'memory.swap.max')
CHILD_FIELDS = ('cgroup.type', 'cgroup.procs', 'cpu.max', 'memory.max',
                'pids.max', 'memory.swap.max')

@dataclass(frozen=True)
class SourceRow:
    field: str
    data: bytes
    digest: str

@dataclass(frozen=True)
class ProfileReceipt:
    state: str
    reason: str
    structural_match: bool = False
    source_authenticated: bool = False
    unit_cleanup_verified: bool = False
    runtime_authorized: bool = False
    release_authorized: bool = False


def verify_rows(rows, names, expected):
    require(type(rows) is tuple and len(rows) == len(names) == len(expected))
    for row, name, raw in zip(rows, names, expected):
        require(type(row) is SourceRow and row.field == name)
        require(type(row.data) is bytes and len(row.data) <= MAX_FIELD)
        require(type(raw) is bytes and row.data == raw)
        require(type(row.digest) is str and sha256(row.data).hexdigest() == row.digest)


def parent_values(sample):
    return (sample.cgroup_type, sample.parent_procs, sample.controllers,
            sample.subtree_control, *sample.parent_limits)


def review_profile(before, empty, after, before_rows, child_rows, after_rows,
                   manager_before, manager_after, manager_absence):
    """Structural correlation only; no source authentication or manager query."""
    if not ENABLED:
        return ProfileReceipt('BLOCKED', 'INACTIVE')
    return validate_profile(before, empty, after, before_rows, child_rows, after_rows,
                            manager_before, manager_after, manager_absence)


def validate_profile(before, empty, after, before_rows, child_rows, after_rows,
                     manager_before, manager_after, manager_absence):
    """Pure declared-fixture validation; no authority, collection or activation."""
    try:
        require(type(before) is BindingSample and type(after) is BindingSample)
        require(type(empty) is EmptyChildSample)
        verify_rows(before_rows, PARENT_FIELDS, parent_values(before))
        verify_rows(after_rows, PARENT_FIELDS, parent_values(after))
        verify_rows(child_rows, CHILD_FIELDS, (empty.cgroup_type, empty.child_procs, *empty.limits))
        for raw in (manager_before, manager_after, manager_absence):
            require(type(raw) is bytes and 0 < len(raw) <= MAX_MANAGER)
        require(manager_before == before.manager and manager_after == after.manager)
        inspect_empty_fixture(before, empty, after)
        inspect_manager_absence(manager_absence, before.unit)
        return ProfileReceipt('BLOCKED', 'STRUCTURAL_ONLY', True)
    except (ValueError, TypeError, AttributeError, OverflowError, RecursionError):
        return ProfileReceipt('BLOCKED', 'INVALID_OR_INCOMPLETE')
    except Exception:
        return ProfileReceipt('BLOCKED', 'INTERNAL_ERROR')
