"""Inactive held-phase acquisition composition, not a lifecycle authority.
Retain both original cgroup capture windows and the outer local call windows.
No activation, process creation directly, retry, release or barrier assertion.
"""
from dataclasses import dataclass
import time
from d1_candidate import BASELINE
from d1_owned_cycle import DeclaredWindow, OwnedPhase, window_key
from d1_temporal_review import capture_manager_window, correlate_outer, Review
from d1_profile_supervisor import collect_regular, collect_proc, Result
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
