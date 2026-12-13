"""Inactive documentary composition of owned cgroup snapshots, not borrowed FDs.
No acquisition, execution authority, or proof of a shared VM or clock.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from d1_candidate import BASELINE
from d1_cgroup_supervisor import CgroupSnapshot
from d1_cgroup_profile import PARENT_FIELDS, CHILD_FIELDS
from d1_native_evidence import (BindingSample, EmptyChildSample, inspect_empty_fixture,
    parse_properties, pid_set, limits_ok, LIMITS, require)
from d1_held_evidence import inspect_manager_absence

ENABLED = False
PHASES = ('before', 'empty', 'held', 'after')

@dataclass(frozen=True)
class DeclaredWindow:
    run_id: str
    vm_id: str
    baseline: str
    unit: str
    start_ns: int
    end_ns: int
    deadline_ns: int

@dataclass(frozen=True)
class OwnedPhase:
    window: DeclaredWindow
    snapshot: CgroupSnapshot
    manager_before: bytes
    manager_after: bytes

@dataclass(frozen=True)
class AbsenceClaim:
    window: DeclaredWindow
    raw: bytes

@dataclass(frozen=True)
class Receipt:
    state: str = 'BLOCKED'
    reason: str = 'INACTIVE'
    structural_match: bool = False
    correlation_sha256: str | None = None
    source_authenticated: bool = False
    deadline_enforced: bool = False
    runtime_authorized: bool = False
    release_authorized: bool = False
    unit_cleanup_verified: bool = False
    enforcement_verified: bool = False


def window_key(w):
    require(type(w) is DeclaredWindow and w.baseline == BASELINE)
    require(all(type(s) is str and 0 < len(s) <= 128 for s in (w.run_id,w.vm_id,w.unit)))
    require(all(type(n) is int for n in (w.start_ns,w.end_ns,w.deadline_ns)))
    require(0 <= w.start_ns <= w.end_ns <= w.deadline_ns < 2**64)
    return w.run_id,w.vm_id,w.baseline,w.unit


def values(rows, names):
    require(type(rows) is tuple and len(rows)==len(names))
    result=[]
    for row,name in zip(rows,names):
        require(type(row) is tuple and len(row)==4 and row[0]==name)
        ident,digest,raw=row[1:]
        require(type(ident) is tuple and len(ident)==3 and all(type(n) is int and 0<=n<2**64 for n in ident) and ident[1]>0)
        require(type(raw) is bytes and len(raw)<=65536 and sha256(raw).hexdigest()==digest)
        result.append(raw)
    return tuple(result)


def snapshot_digest(s):
    from dataclasses import fields
    def encode(v, depth=0):
        require(depth<=6)
        if v is None: return ['none']
        if type(v) is bytes:
            require(len(v)<=65536)
            return ['bytes',len(v),sha256(v).hexdigest()]
        if type(v) is tuple:
            require(len(v)<=128)
            return ['tuple',[encode(x,depth+1) for x in v]]
        if type(v) is str:
            require(len(v)<=4096)
            return ['str',v]
        if type(v) is int:
            require(0<=v<2**64)
            return ['int',v]
        raise ValueError('INVALID_SNAPSHOT')
    return sha256(json.dumps([(f.name,encode(getattr(s,f.name))) for f in fields(s)],separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest()


def correlate(phases, absence, before, empty, after):
    # Pure checks of caller-supplied decoded snapshots. No collector invocation.
    if not ENABLED:
        return Receipt()
    return validate_owned_cycle(phases, absence, before, empty, after)


def validate_owned_cycle(phases, absence, before, empty, after):
    """Pure declared-fixture validation; always returns a BLOCKED receipt."""
    try:
        require(type(phases) is tuple and len(phases)==4 and type(absence) is AbsenceClaim)
        require(type(before) is BindingSample and type(after) is BindingSample and type(empty) is EmptyChildSample)
        key=window_key(phases[0].window)
        require(key[:2]==(before.run_id,before.vm_id) and key[3]==before.unit)
        first=phases[0].snapshot
        stable=lambda s:(s.path,s.process_key,s.process_directory,s.mount_namespace,s.mount_identity,s.parent_identity,s.supervisor_identity,s.marker)
        previous=0; properties=None; rows=[]
        for phase,item in zip(PHASES,phases):
            require(type(item) is OwnedPhase and type(item.snapshot) is CgroupSnapshot)
            w,s=item.window,item.snapshot
            require(window_key(w)==key and previous<=w.start_ns<=s.start_ns<=s.end_ns<=w.end_ns)
            require(s.phase==phase and s.unit==key[3] and stable(s)==stable(first))
            previous=w.end_ns
            a=parse_properties(item.manager_before,s.unit,s.process_key[0],s.path)
            b=parse_properties(item.manager_after,s.unit,s.process_key[0],s.path)
            if properties is None: properties=a
            require(a==b==properties)
            parent=values(s.parent_rows,PARENT_FIELDS)
            sup=values(s.supervisor_row,('cgroup.procs',))
            child=values(s.child_rows,CHILD_FIELDS if phase in ('empty','held') else ())
            proc=values(s.proc_before,('stat','cgroup','mountinfo','status'))
            values(s.proc_after,('stat','cgroup','mountinfo','status'))
            if phase in ('before','after'):
                sample=before if phase=='before' else after
                require((sample.pid,sample.proc_start_ticks,sample.uid)==(s.process_key[0],s.process_key[2],s.parent_identity[2]))
                require(sample.root_identity==s.parent_path_identity and sample.fd_identity==s.parent_identity)
                require(sample.marker==s.marker and sample.owned_subdirs==s.subdirs)
                require((sample.proc_cgroup,sample.mountinfo,sample.proc_status)==proc[1:])
                require(sample.manager==item.manager_before and sample.supervisor_procs==sup[0])
                require((sample.cgroup_type,sample.parent_procs,sample.controllers,sample.subtree_control,*sample.parent_limits)==parent)
            elif phase=='empty':
                require(empty.child_identity==s.child_path_identity and empty.child_fd_identity==s.child_identity)
                require((empty.cgroup_type,empty.child_procs,*empty.limits)==child and empty.parent_subtree_control==parent[3])
            else:
                require(s.child_identity==empty.child_identity==s.child_path_identity)
                require(len(pid_set(child[1]))==1 and before.pid not in pid_set(child[1]))
                require(limits_ok(child[2:],exact=True)==LIMITS)
            # Commit to all snapshot fields (including raw row bytes), not a borrowed capture.
            rows.append((phase,w.start_ns,w.end_ns,w.deadline_ns,snapshot_digest(s),sha256(item.manager_before).hexdigest(),sha256(item.manager_after).hexdigest()))
        require(window_key(absence.window)==key and previous<=absence.window.start_ns)
        inspect_empty_fixture(before,empty,after)
        inspect_manager_absence(absence.raw,before.unit)
        w=absence.window
        digest=sha256(json.dumps(('OWNED_DECLARED_V1',key,rows,(w.start_ns,w.end_ns,w.deadline_ns,sha256(absence.raw).hexdigest())),separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest()
        return Receipt(reason='DECLARED_CGROUP_LIFECYCLE_ONLY',structural_match=True,correlation_sha256=digest)
    except (ValueError,TypeError,AttributeError,IndexError,OverflowError,RecursionError):
        return Receipt(reason='INVALID_OR_INCOMPLETE')
    except Exception:
        return Receipt(reason='INTERNAL_ERROR')
