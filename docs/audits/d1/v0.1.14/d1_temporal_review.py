"""Inactive temporal wrapper and outer subordinate identity correlation.
No clock, caller identity, source authenticity, or process containment is certified.
Existing collectors remain disabled; no activation, retry or release path.
"""
from dataclasses import dataclass
from hashlib import sha256
import time
from d1_candidate import BASELINE
from d1_owned_cycle import DeclaredWindow, AbsenceClaim, OwnedPhase, window_key
from d1_cgroup_supervisor import (run_fixed, decode_cgroup, PHASES, UNIT_RE,
    READ_BUDGET_NS, remaining)
from d1_profile_supervisor import collect_regular, collect_proc, Result, local_deadline
from d1_native_evidence import require, parse_properties, pid_set, own_path, decode, LIMITS, limits_ok
from d1_held_evidence import subordinate_id, process_status, inspect_manager_absence, CHILD_NAME
import re

ENABLED = False

@dataclass(frozen=True)
class Review:
    state: str = 'BLOCKED'
    reason: str = 'INACTIVE'
    evidence: tuple = ()
    runtime_authorized: bool = False
    release_authorized: bool = False
    source_authenticated: bool = False
    deadline_enforced: bool = False
    inner_identity_verified: bool = False
    cleanup_verified: bool = False


def capture_manager_window(run_id, vm_id, unit, phase=None, pid=None, expected_start=None, parent_deadline=None):
    # The clock is read here, not supplied by the caller. Identity of this clock
    # and its relation to the target VM remain unqualified. No outer watchdog.
    if not ENABLED:
        return Review()
    try:
        require(type(unit) is str and re.fullmatch(UNIT_RE,unit))
        start=time.monotonic_ns(); deadline,total_deadline=local_deadline(start,parent_deadline)
        if phase is None:
            require(pid is None and expected_start is None)
            raw=run_fixed('manager_absence',unit,None,None,deadline,total_deadline)
            inspect_manager_absence(raw,unit)
            remaining(deadline)
            w=DeclaredWindow(run_id,vm_id,BASELINE,unit,start,time.monotonic_ns(),deadline)
            window_key(w)
            return Review(reason='LOCAL_CLOCK_ABSENCE_ONLY',evidence=(AbsenceClaim(w,raw),))
        require(phase in PHASES and type(pid) is int and 0<pid<2**31)
        require(type(expected_start) is int and 0<expected_start<2**64)
        first=run_fixed('manager_active',unit,pid,phase,deadline,total_deadline)
        raw=run_fixed('cgroup',unit,pid,phase,deadline,total_deadline)
        s=decode_cgroup(raw,pid,expected_start,unit,phase,start,deadline)
        last=run_fixed('manager_active',unit,pid,phase,deadline,total_deadline)
        require(parse_properties(first,unit,pid,s.path)==parse_properties(last,unit,pid,s.path))
        remaining(deadline)
        w=DeclaredWindow(run_id,vm_id,BASELINE,unit,start,time.monotonic_ns(),deadline)
        window_key(w)
        require(w.start_ns<=s.start_ns<=s.end_ns<=w.end_ns)
        return Review(reason='LOCAL_CLOCK_CGROUP_ONLY',evidence=(OwnedPhase(w,s,first,last),))
    except Exception:
        # No partial receipt or retry on errors, including unconfirmed reap.
        return Review(reason='ACQUISITION_BLOCKED')


def correlate_outer(held, regular, proc, runner_user, runner_uid, runner_gid):
    # Only decoded, caller-supplied structural evidence. Never fabricate inner
    # namespace observations, barrier assertions or FD census for held parser.
    if not ENABLED:
        return Review()
    return validate_outer(held, regular, proc, runner_user, runner_uid, runner_gid)


def validate_outer(held, regular, proc, runner_user, runner_uid, runner_gid):
    """Pure declared-fixture correlation; no inner or runtime authority."""
    try:
        require(type(held) is OwnedPhase and held.snapshot.phase=='held')
        w=held.window; window_key(w); s=held.snapshot
        require(type(regular) is Result and regular.code=='REGULAR_SUBSET_STRUCTURAL_ONLY' and regular.worker_reaped is True)
        require(type(proc) is Result and proc.code=='PROC_SUBSET_STRUCTURAL_ONLY' and proc.worker_reaped is True)
        require(regular.state==proc.state=='BLOCKED')
        r=regular.structural_rows
        require(type(r) is tuple and len(r)==2)
        for row,name in zip(r,('subuid','subgid')):
            require(type(row) is tuple and len(row)==6 and row[0]==name)
            require(type(row[5]) is bytes and len(row[5])<=65536 and sha256(row[5]).hexdigest()==row[4])
            require(w.start_ns<=row[2]<=row[3]<=w.end_ns)
        key,directory,statid,first,last,rows,start,end=proc.structural_rows
        require(w.start_ns<=start<=end<=w.end_ns and r[1][3]<=start)
        from d1_proc_worker import process_identity
        require(key==process_identity(first)==process_identity(last) and key[1]==s.process_key[0])
        require(type(rows) is tuple and tuple(row[0] for row in rows)==('status','cgroup','uid_map','gid_map','mountinfo'))
        for row in rows:
            require(type(row) is tuple and len(row)==4 and type(row[3]) is bytes and len(row[3])<=65536 and sha256(row[3]).hexdigest()==row[2])
        status,cgroup,uidmap,gidmap,_=(row[3] for row in rows)
        require(runner_uid==s.parent_identity[2])
        uid=subordinate_id(uidmap,r[0][5],runner_user,runner_uid,runner_uid)
        gid=subordinate_id(gidmap,r[1][5],runner_user,runner_uid,runner_gid)
        require(process_status(status,uid,gid))
        expected=str(own_path(s.proc_before[1][3],s.unit).parent / CHILD_NAME)
        require(decode(cgroup).splitlines()==['0::'+expected])
        require(pid_set(s.child_rows[1][3])=={key[0]})
        require(limits_ok(tuple(row[3] for row in s.child_rows[2:]),exact=True)==LIMITS)
        return Review(reason='OUTER_SUBORDINATE_STRUCTURAL_ONLY')
    except Exception:
        return Review(reason='OUTER_CORRELATION_BLOCKED')
