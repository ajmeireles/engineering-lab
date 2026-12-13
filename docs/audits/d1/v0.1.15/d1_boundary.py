"""Inactive acquisition contract and structured denial boundary.
No host acquisition, no execution authorization, no authenticated provenance.
The original v0.1.2 modules remain unchanged. Do not import or call yet.
"""
from dataclasses import dataclass
from d1_acquisition import FIELDS, MANAGER, ORDER, MAX_FIELD, MAX_PHASE, identity, digest
from d1_integration import review_integrated, ReviewReceipt

# Source roles are normative categories, not caller-selectable paths.
# All strategies are UNQUALIFIED on the target. No generic pread fallback.
SOURCE_ROLES = {
    'proc_cgroup': 'SUPERVISOR_PROC_CGROUP', 'mountinfo': 'SUPERVISOR_PROC_MOUNTINFO',
    'proc_status': 'SUPERVISOR_PROC_STATUS', 'cgroup_type': 'OWNED_CGROUP_TYPE',
    'parent_procs': 'OWNED_PARENT_PROCS', 'supervisor_procs': 'OWNED_SUPERVISOR_PROCS',
    'controllers': 'OWNED_PARENT_CONTROLLERS', 'subtree_control': 'OWNED_PARENT_SUBTREE',
    'parent_subtree_control': 'OWNED_PARENT_SUBTREE', 'child_procs': 'OWNED_CHILD_PROCS',
    'uid_map': 'HELD_PROC_UID_MAP', 'gid_map': 'HELD_PROC_GID_MAP',
    'subuid': 'HOST_SUBUID', 'subgid': 'HOST_SUBGID',
    'outer_status': 'HELD_OUTER_PROC_STATUS', 'inner_status': 'HELD_INNER_PROC_STATUS',
    'outer_cgroup': 'HELD_OUTER_PROC_CGROUP', 'manager': 'OWN_USER_MANAGER_REPLY',
}
LIMIT_NAMES = ('cpu.max', 'memory.max', 'pids.max', 'memory.swap.max')
for _prefix in ('parent_limits', 'limits', 'child_limits'):
    for _name in LIMIT_NAMES:
        SOURCE_ROLES[_prefix + '.' + _name] = _prefix.upper() + ':' + _name

@dataclass(frozen=True)
class SourceClaim:
    phase: str
    field: str
    role: str
    collector_id: str
    lease_id: str
    object_identity: tuple[int, int, int] | None
    payload_sha256: str
    start_ns: int
    end_ns: int
    deadline_ns: int
    classification: str = 'UNAUTHENTICATED_DECLARATION'

@dataclass(frozen=True)
class BoundaryResult:
    state: str
    code: str
    structural_review: bool = False
    source_authenticated: bool = False
    deadline_enforced: bool = False
    runtime_authorized: bool = False
    release_authorized: bool = False
    retry_authorized: bool = False
    receipt: ReviewReceipt | None = None


def require(ok):
    if not ok:
        raise ValueError('BOUNDARY_CONTRACT_MISMATCH')


def review_claims(captures, claims):
    """Check declared source/lease/time correspondence only, not actual origin.
    No caller-controlled boolean can turn these declarations into authorization.
    """
    from hashlib import sha256
    require(type(captures) is tuple and len(captures) == len(ORDER))
    require(type(claims) is tuple and len(claims) == len(ORDER))
    seen_leases = set()
    collector = None
    previous_end = 0
    for phase, capture, rows in zip(ORDER, captures, claims):
        require(capture.phase == phase and type(rows) is tuple)
        names = FIELDS[phase] + (('manager',) if phase in MANAGER else ())
        require(len(rows) == len(names) == len(capture.fields))
        for name, field, row in zip(names, capture.fields, rows):
            require(type(row) is SourceClaim and row.phase == phase and row.field == name)
            role = SOURCE_ROLES[name]
            if name == 'cgroup_type':
                role = 'OWNED_CHILD_CGROUP_TYPE' if phase == 'empty' else 'OWNED_PARENT_CGROUP_TYPE'
            require(row.role == role and field.name == name)
            require(row.classification == 'UNAUTHENTICATED_DECLARATION')
            require(identity(row.collector_id) and identity(row.lease_id))
            if collector is None:
                collector = row.collector_id
            require(row.collector_id == collector and row.lease_id not in seen_leases)
            seen_leases.add(row.lease_id)
            require(row.object_identity == field.identity and digest(row.payload_sha256))
            require(type(field.data) is bytes and len(field.data) <= MAX_FIELD)
            require(row.payload_sha256 == sha256(field.data).hexdigest())
            require(all(type(x) is int for x in (row.start_ns, row.end_ns, row.deadline_ns)))
            require(0 <= previous_end <= row.start_ns <= row.end_ns <= row.deadline_ns < 2**64)
            previous_end = row.end_ns
        require(sum(len(f.data) for f in capture.fields) <= MAX_PHASE)
    return True


def review_blocked(observations, captures, before, empty, held, after, claims):
    """Structured boundary for offline structural review, not a host adapter.
    No partial receipt returned on failure; no retry or fallback. No raw error text.
    A timeout reported by a future caller is not proof of deadline enforcement.
    """
    try:
        review_claims(captures, claims)
        receipt = review_integrated(observations, captures, before, empty, held, after)
        require(type(receipt) is ReviewReceipt and receipt.state == 'BLOCKED')
        require(receipt.runtime_authorized is False and receipt.release_authorized is False)
        require(receipt.source_authenticated is False and receipt.enforcement_verified is False)
        require(receipt.unit_cleanup_verified is False)
        return BoundaryResult('BLOCKED', 'STRUCTURAL_ONLY_UNQUALIFIED_SOURCES', True, receipt=receipt)
    except TimeoutError:
        return BoundaryResult('BLOCKED', 'TIMEOUT_REPORTED')
    except OSError:
        return BoundaryResult('BLOCKED', 'ACQUISITION_OS_ERROR')
    except (ValueError, TypeError, AttributeError, KeyError, IndexError, OverflowError):
        return BoundaryResult('BLOCKED', 'INVALID_OR_INCOMPLETE_EVIDENCE')
    except Exception:
        return BoundaryResult('BLOCKED', 'INTERNAL_REVIEW_ERROR')
