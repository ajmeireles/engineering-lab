# D1 v0.1.5 — inactive procfs acquisition subset

Predecessor 7670719922. Reuses the dedicated worker pattern, fixed field inventory,
owned descriptors, bounded sequential read, no fallback, sanitized failure. Adds
pidfd polling, directory identity and PID/PPID/start-time bracketing. No signals,
namespace operations, migration, writes to host files or process launch in worker.

This is outer procfs only, NOT authenticated: proc mount origin, PID namespace,
expected start ticks, authority and same-VM binding need an independently trusted
collector; pidfd open and directory open are separate operations and do not by
themselves prove they refer to the same lifetime. PID reuse, mutable proc data and
non-atomic snapshots remain risks. The descriptor checks do not prove barrier
retention or FD census. No inner namespace view, cgroupfs, manager acquisition or
cleanup evidence is produced. Per-file EOF/read behavior and deadlines need actual
qualification. No use of arbitrary paths, no generic pread fallback.

Reuse d1_owned_supervisor bounded_output/stop_worker in a future separately pinned
adapter: its current MAX_OUTPUT and decoder are regular-file-specific and MUST NOT
be silently reused for the proc payload. Define parameterized bounded reader with
fixed per-worker limits, exact schema and independent outer deadline before wiring.
Worker is disabled; no execution/import performed. All eight CODE findings remain
open, B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS. No change to prior gates or baseline.
