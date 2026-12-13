"""Inactive held-phase acquisition composition, not a lifecycle authority.
Retain both original cgroup capture windows and the outer local call windows.
No activation, process creation directly, retry, release or barrier assertion.
"""
from dataclasses import dataclass
from d1_candidate import BASELINE
from d1_owned_cycle import (DeclaredWindow, OwnedPhase, AbsenceClaim, Receipt,
                            window_key, correlate, snapshot_digest, validate_owned_cycle)
from d1_temporal_review import correlate_outer, Review, validate_outer
from d1_declared_types import Result
from d1_native_evidence import require, pid_set

ENABLED = False
# Proposed aggregate observation budget; NOT an enforced independent watchdog.
AGGREGATE_NS = 12_000_000_000

@dataclass(frozen=True)
class HeldSchedule:
    window: DeclaredWindow
    call_windows: tuple
    first: OwnedPhase
    last: OwnedPhase
    regular: Result
    proc: Result


def acquire_held(run_id, vm_id, unit, supervisor_pid, supervisor_start,
                 child_pid, child_start, runner_user, runner_uid, runner_gid):
    if not ENABLED:
        return Review()
    try:
        import time
        from d1_temporal_review import capture_manager_window
        from d1_profile_supervisor import collect_regular, collect_proc
        require(type(supervisor_pid) is int and type(child_pid) is int and
                0 < supervisor_pid < 2**31 and 0 < child_pid < 2**31 and
                supervisor_pid != child_pid)
        require(all(type(x) is int and 0 < x < 2**64 for x in (supervisor_start, child_start)))
        start = time.monotonic_ns()
        deadline = start + AGGREGATE_NS
        calls = []

        def observe(label, fn, *args):
            a = time.monotonic_ns()
            require(start <= a < deadline and (not calls or calls[-1][2] <= a))
            result = fn(*args, parent_deadline=deadline)
            b = time.monotonic_ns()
            require(a <= b < deadline)
            calls.append((label, a, b))
            return result

        args = (run_id, vm_id, unit, 'held', supervisor_pid, supervisor_start)
        first = observe('held_before', capture_manager_window, *args)
        require(type(first) is Review and first.reason == 'LOCAL_CLOCK_CGROUP_ONLY' and len(first.evidence) == 1)
        a = first.evidence[0]
        require(type(a) is OwnedPhase and pid_set(a.snapshot.child_rows[1][3]) == {child_pid})
        regular = observe('regular', collect_regular)
        require(type(regular) is Result and regular.code == 'REGULAR_SUBSET_STRUCTURAL_ONLY' and regular.worker_reaped is True)
        proc = observe('child_proc', collect_proc, child_pid, child_start)
        require(type(proc) is Result and proc.code == 'PROC_SUBSET_STRUCTURAL_ONLY' and proc.worker_reaped is True)
        last = observe('held_after', capture_manager_window, *args)
        require(type(last) is Review and last.reason == 'LOCAL_CLOCK_CGROUP_ONLY' and len(last.evidence) == 1)
        b = last.evidence[0]
        require(type(b) is OwnedPhase and pid_set(b.snapshot.child_rows[1][3]) == {child_pid})
        end = time.monotonic_ns()
        require(calls[-1][2] <= end < deadline)
        w = DeclaredWindow(run_id, vm_id, BASELINE, unit, start, end, deadline)
        require(window_key(a.window) == window_key(b.window) == window_key(w))
        for item, call in ((a, calls[0]), (b, calls[3])):
            require(call[1] <= item.window.start_ns <= item.snapshot.start_ns <= item.snapshot.end_ns <= item.window.end_ns <= call[2])
        require(a.window.end_ns <= b.window.start_ns)
        for row in regular.structural_rows:
            require(calls[1][1] <= row[2] <= row[3] <= calls[1][2])
        require(calls[2][1] <= proc.structural_rows[-2] <= proc.structural_rows[-1] <= calls[2][2])
        def stable(s):
            return (s.unit, s.phase, s.path, s.process_key, s.process_directory,
                    s.mount_namespace, s.mount_identity, s.parent_identity,
                    s.parent_path_identity, s.supervisor_identity, s.child_identity,
                    s.child_path_identity, s.marker, s.subdirs, s.parent_rows,
                    s.supervisor_row, s.child_rows)
        require(stable(a.snapshot) == stable(b.snapshot))
        require(a.manager_before == a.manager_after == b.manager_before == b.manager_after)
        # A separate correlation view uses the enclosing window; originals remain
        # unchanged in HeldSchedule. It does NOT extend either snapshot's time.
        for item in (a, b):
            view = OwnedPhase(w, item.snapshot, item.manager_before, item.manager_after)
            checked = correlate_outer(view, regular, proc, runner_user, runner_uid, runner_gid)
            require(type(checked) is Review and checked.reason == 'OUTER_SUBORDINATE_STRUCTURAL_ONLY')
        require(proc.structural_rows[0] == (child_pid, supervisor_pid, child_start))
        require(time.monotonic_ns() < deadline)
        return Review(reason='HELD_SCHEDULE_STRUCTURAL_ONLY',
                      evidence=(HeldSchedule(w, tuple(calls), a, b, regular, proc),))
    except Exception:
        return Review(reason='HELD_SCHEDULE_BLOCKED')


@dataclass(frozen=True)
class ScheduleCommitment:
    # Only bounded tuple/bytes/int/string fields for existing snapshot_digest.
    calls: tuple
    regular_rows: tuple
    proc_rows: tuple
    first_digest: str
    last_digest: str
    last_manager_before: bytes
    last_manager_after: bytes
    last_window: tuple
    runner: tuple
    lifecycle_digest: str
    enclosing_window: tuple


def review_owned_lifecycle(phases, absence, before, empty, after, schedule,
                           runner_user, runner_uid, runner_gid):
    """Compose existing reviews; caller-supplied evidence, not live authority.

    No collection, retry, bootstrap, inner-view or release is performed here.
    Both held endpoints must be retained; the original lifecycle uses the first.
    """
    if not ENABLED:
        return Receipt()
    return validate_owned_lifecycle(phases, absence, before, empty, after, schedule,
                                    runner_user, runner_uid, runner_gid)


def validate_owned_lifecycle(phases, absence, before, empty, after, schedule,
                             runner_user, runner_uid, runner_gid):
    """Pure declared-fixture composition; no acquisition or authorization."""
    try:
        require(type(schedule) is HeldSchedule and type(phases) is tuple and len(phases)==4)
        require(type(absence) is AbsenceClaim and phases[2] == schedule.first)
        w=schedule.window
        key=window_key(w)
        require(0 < w.deadline_ns-w.start_ns <= AGGREGATE_NS)
        require(all(type(item) is OwnedPhase and window_key(item.window)==key for item in phases))
        require(window_key(absence.window)==key)
        require(phases[1].window.end_ns <= w.start_ns <= w.end_ns <= phases[3].window.start_ns)
        require(type(schedule.call_windows) is tuple and len(schedule.call_windows)==4)
        previous=w.start_ns
        for call,label in zip(schedule.call_windows,('held_before','regular','child_proc','held_after')):
            require(type(call) is tuple and len(call)==3 and call[0]==label)
            require(type(call[1]) is int and type(call[2]) is int and previous<=call[1]<=call[2]<=w.end_ns)
            previous=call[2]
        a,b=schedule.first,schedule.last
        for item,call in ((a,schedule.call_windows[0]),(b,schedule.call_windows[3])):
            require(type(item) is OwnedPhase and window_key(item.window)==key and item.snapshot.phase=='held')
            require(call[1]<=item.window.start_ns<=item.snapshot.start_ns<=item.snapshot.end_ns<=item.window.end_ns<=call[2])
            require(item.window.deadline_ns<=w.deadline_ns)
        def stable(s):
            return (s.unit,s.phase,s.path,s.process_key,s.process_directory,s.mount_namespace,
                    s.mount_identity,s.parent_identity,s.parent_path_identity,s.supervisor_identity,
                    s.child_identity,s.child_path_identity,s.marker,s.subdirs,s.parent_rows,
                    s.supervisor_row,s.child_rows)
        require(stable(a.snapshot)==stable(b.snapshot))
        require(a.manager_before==a.manager_after==b.manager_before==b.manager_after)
        r,p=schedule.regular,schedule.proc
        require(type(r) is Result and type(p) is Result)
        require(type(r.structural_rows) is tuple and len(r.structural_rows)==2)
        require(type(p.structural_rows) is tuple and len(p.structural_rows)==8)
        for row in r.structural_rows:
            require(schedule.call_windows[1][1]<=row[2]<=row[3]<=schedule.call_windows[1][2])
        require(schedule.call_windows[2][1]<=p.structural_rows[-2]<=p.structural_rows[-1]<=schedule.call_windows[2][2])
        require(type(runner_user) is str and 0<len(runner_user)<=128)
        require(type(runner_uid) is int and type(runner_gid) is int and 0<runner_uid<2**32 and 0<runner_gid<2**32)
        for item in (a,b):
            view=OwnedPhase(w,item.snapshot,item.manager_before,item.manager_after)
            checked=validate_outer(view,r,p,runner_user,runner_uid,runner_gid)
            require(type(checked) is Review and checked.state=='BLOCKED' and checked.reason=='OUTER_SUBORDINATE_STRUCTURAL_ONLY')
        lifecycle=validate_owned_cycle(phases,absence,before,empty,after)
        require(type(lifecycle) is Receipt and lifecycle.state=='BLOCKED' and lifecycle.structural_match is True)
        require(type(lifecycle.correlation_sha256) is str and len(lifecycle.correlation_sha256)==64)
        # Reuse canonical typed commitment; original endpoint windows remain distinct.
        commitment=ScheduleCommitment(schedule.call_windows,r.structural_rows,p.structural_rows,
            snapshot_digest(a.snapshot),snapshot_digest(b.snapshot),b.manager_before,b.manager_after,
            (b.window.start_ns,b.window.end_ns,b.window.deadline_ns),(runner_user,runner_uid,runner_gid),
            lifecycle.correlation_sha256,(key,w.start_ns,w.end_ns,w.deadline_ns))
        return Receipt(reason='DECLARED_LIFECYCLE_OUTER_ONLY',structural_match=True,
                       correlation_sha256=snapshot_digest(commitment))
    except Exception:
        return Receipt(reason='LIFECYCLE_COMPOSITION_BLOCKED')
