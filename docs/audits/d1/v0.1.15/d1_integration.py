"""Inactive integration of existing decision and evidence parsers with raw capture chain.
No native operations, no import/execute authorization, no flag injection, no release.
Even complete matching evidence is a structural review only.
"""
from dataclasses import dataclass, fields
from hashlib import sha256
import json
from d1_candidate import Observation, Stage, assess
from d1_native_evidence import BindingSample, EmptyChildSample
from d1_held_evidence import HeldChildSample, inspect_held_child, inspect_manager_absence
from d1_acquisition import FIELDS, LIMITS, verify_chain, require


@dataclass(frozen=True)
class ReviewReceipt:
    state: str
    capture_chain_sha256: str
    structural_match: bool
    metadata_sha256: str
    completed_declared_stages: tuple[str, ...]
    reason: str
    declared_decision_reason: str
    runtime_authorized: bool = False
    release_authorized: bool = False
    source_authenticated: bool = False
    enforcement_verified: bool = False
    unit_cleanup_verified: bool = False


def compare_raw(sample, capture):
    # Compare every raw parser input with the corresponding exact captured bytes.
    # Non-byte metadata (PID, owner, namespace, barrier, FD closure) remains
    # externally supplied and unauthenticated, not silently upgraded to proof.
    values = {}
    for name in FIELDS[capture.phase]:
        key, sep, suffix = name.partition('.')
        value = getattr(sample, key)
        if sep:
            value = value[LIMITS.index(suffix)]
        require(type(value) is bytes)
        values[name] = value
    if capture.phase in ('before', 'after'):
        require(type(sample.manager) is bytes)
        values['manager'] = sample.manager
    require(tuple(values) == tuple(f.name for f in capture.fields))
    require(all(values[f.name] == f.data for f in capture.fields))
    require((sample.run_id, sample.vm_id) == (capture.run_id, capture.vm_id))


def metadata_digest(samples, chain):
    # Bind non-byte claims to the receipt too, without asserting authenticity.
    def scalar(value, depth=0):
        require(depth<=3)
        if type(value) is bytes:
            require(len(value)<=65536)
            return ('bytes', len(value), sha256(value).hexdigest())
        if type(value) is tuple:
            require(len(value)<=128)
            return ('tuple', tuple(scalar(v, depth+1) for v in value))
        if type(value) is str:
            require(len(value)<=4096)
            return ('str', value)
        if type(value) is int:
            require(0<=value<2**128)
            return ('int', value)
        if type(value) is bool:
            return ('bool', value)
        raise ValueError('INVALID_SAMPLE_METADATA')
    rows = tuple(tuple((f.name, scalar(getattr(sample,f.name))) for f in fields(sample)) for sample in samples)
    return sha256(json.dumps(('MLLM_D1_METADATA_0.1.0', chain, rows),ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()


def review_integrated(observations, captures, before, empty, held, after):
    """Only structural review; exceptions deny rather than authorize anything."""
    chain = verify_chain(captures)
    require(type(before) is BindingSample and type(after) is BindingSample and
            type(empty) is EmptyChildSample and type(held) is HeldChildSample)
    for sample, capture in zip((before, empty, held, after), captures[:4]):
        compare_raw(sample, capture)
    require(type(observations) is tuple and len(observations) > 0)
    require(all(type(o) is Observation and (o.run_id, o.vm_id)==(before.run_id,before.vm_id) for o in observations))
    # These are complementary structural observations, not live proof of a
    # same-VM lifecycle. Existing predicates and decision core are reused.
    # inspect_held_child already calls the empty-fixture review; no duplicate evaluation.
    inspect_held_child(before, empty, held, after)
    inspect_manager_absence(captures[4].fields[0].data, before.unit)
    # Native captures cover only these three declared stages. Other stages
    # have no raw native proof here. Never infer preflight/authority/finance.
    bound = {Stage.SUPERVISOR: captures[3].sha256,
             Stage.CHILD_HELD: captures[2].sha256,
             Stage.CLEANUP: captures[4].sha256}
    for observation in observations:
        require(type(observation.stage) is Stage)
        if observation.stage in bound:
            require(observation.evidence_sha256 == bound[observation.stage])
    metadata = metadata_digest((before, empty, held, after), chain)
    decision = assess(observations)
    require(decision.state == 'BLOCKED' and decision.runtime_authorized is False and decision.release_authorized is False)
    return ReviewReceipt('BLOCKED', chain, True, metadata, decision.completed,
                         'DECLARATIONS_AND_HASHES_NOT_AUTHENTICATED_NO_OPERATIONAL_AUTHORIZATION',
                         decision.reason)
