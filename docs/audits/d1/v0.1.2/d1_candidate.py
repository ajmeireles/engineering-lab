"""D1 inactive candidate. Pure decision logic; no host adapter or entrypoint.
Do not execute or import until separately authorized. No runtime authorization.
"""
from dataclasses import dataclass
from enum import Enum

BASELINE = '75dec018e43b8205e669817be82baf0dc5f0a15df8a67fa15ec70544f5b870f8'
RUNTIME_AUTHORIZED = False
RELEASE_AUTHORIZED = False
LIMITS = (100000, 100000, 268435456, 64, 0)  # CPU quota/period, bytes, tasks, swap

class Stage(Enum):
    PREFLIGHT = 'preflight'
    BOOTSTRAP = 'bootstrap'
    HANDOFF = 'handoff'
    SUPERVISOR = 'supervisor'
    CHILD_HELD = 'child_held'
    CLEANUP = 'cleanup'
    RECEIPT = 'receipt'

# Exact observation fields, not host observations or authorization tokens.
REQUIRED = {
    Stage.PREFLIGHT: ('component_inventory_verified', 'supplier_provenance_verified', 'licenses_verified', 'cost_preflight_verified', 'authority_verified'),
    Stage.BOOTSTRAP: ('bootstrap_scope_separately_approved', 'bootstrap_limits_verified', 'helpers_verified', 'bootstrap_reaped'),
    Stage.HANDOFF: ('single_nsfs_reference', 'namespace_type_verified', 'owner_inode_maps_verified', 'handoff_origin_verified', 'no_extra_descriptors'),
    Stage.SUPERVISOR: ('manager_nnp_verified', 'kernel_nnp_verified', 'binding_before_after_verified', 'parent_child_limits_verified', 'no_overlapping_units'),
    Stage.CHILD_HELD: ('subordinate_identity_verified', 'membership_verified', 'groups_and_capabilities_empty', 'control_descriptors_closed', 'credentials_absent', 'filesystem_policy_verified', 'network_policy_verified', 'syscall_policy_verified', 'devices_policy_verified', 'process_boundary_verified'),
    Stage.CLEANUP: ('descendants_terminated', 'child_removed', 'controllers_restored', 'both_units_reaped', 'all_known_descriptors_closed'),
    Stage.RECEIPT: ('sanitized_evidence_verified', 'cost_reconciled', 'terminal_observation_verified'),
}

@dataclass(frozen=True)
class Observation:
    stage: Stage
    baseline_sha256: str
    run_id: str
    vm_id: str
    evidence_sha256: str
    flags: tuple[tuple[str, bool], ...]
    limits: tuple[int, int, int, int, int] | None = None

@dataclass(frozen=True)
class Decision:
    state: str
    completed: tuple[str, ...]
    reason: str
    runtime_authorized: bool = False
    release_authorized: bool = False


def _digest(value: object) -> bool:
    return type(value) is str and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def _identity(value: object) -> bool:
    return type(value) is str and 0 < len(value) <= 128 and all(c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in value)


def assess(observations: tuple[Observation, ...]) -> Decision:
    """Assess a bounded record sequence. Does not authenticate evidence or cause effects.
    Even fully populated records cannot authorize release or produce PASS_INTEGRATED.
    Any failure is terminal for this assessment; no retry or fallback is implemented.
    """
    completed = []
    def blocked(reason: str) -> Decision:
        return Decision('BLOCKED', tuple(completed), reason)
    if type(observations) is not tuple or len(observations) > len(Stage):
        return blocked('INVALID_SEQUENCE')
    run = vm = None
    for expected, observed in zip(Stage, observations):
        if type(observed) is not Observation or observed.stage is not expected:
            return blocked('INVALID_STAGE_ORDER')
        if observed.baseline_sha256 != BASELINE or not _digest(observed.evidence_sha256):
            return blocked('INVALID_BASELINE_OR_DIGEST')
        if not _identity(observed.run_id) or not _identity(observed.vm_id):
            return blocked('INVALID_IDENTITY')
        if run is None:
            run, vm = observed.run_id, observed.vm_id
        if (observed.run_id, observed.vm_id) != (run, vm):
            return blocked('CROSS_RUN_OR_VM')
        if type(observed.flags) is not tuple:
            return blocked('INVALID_FLAGS')
        names = []
        for pair in observed.flags:
            if type(pair) is not tuple or len(pair) != 2 or type(pair[0]) is not str or pair[1] is not True:
                return blocked('MISSING_OR_UNVERIFIED_CONTROL')
            names.append(pair[0])
        if len(names) != len(set(names)) or set(names) != set(REQUIRED[expected]):
            return blocked('UNEXPECTED_OR_MISSING_CONTROL')
        if expected in (Stage.BOOTSTRAP, Stage.SUPERVISOR, Stage.CHILD_HELD):
            if type(observed.limits) is not tuple or any(type(x) is not int for x in observed.limits) or observed.limits != LIMITS:
                return blocked('LIMIT_MISMATCH')
        elif observed.limits is not None:
            return blocked('UNEXPECTED_LIMIT_RECORD')
        completed.append(expected.value)
    return Decision('BLOCKED', tuple(completed), 'NO_OPERATIONAL_AUTHORIZATION_OR_AUTHENTICATED_HOST_EVIDENCE')
