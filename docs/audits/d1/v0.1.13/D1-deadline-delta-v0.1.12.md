# D1 v0.1.12 — shared absolute deadline, inactive

Predecessor 7671003014 / v0.1.11. Four existing modules updated; original bytes in history-v0.1.11 and predecessor ZIP. No new runtime module. Historical manifests refer to historical names, not the current modified sources.

The held scheduler passes its absolute monotonic deadline to each acquisition. The profile supervisor caps individual read at 2 s and total at 3 s, reserving 1 s for cleanup inside the shared limit. Manager/cgroup queries share one local read deadline and one cleanup ceiling. Termination is still attempted on expiry; waiting is bounded by the remaining deadline and failure to reap is reported. No new retry. Successful evidence is rejected if the total deadline is exceeded.

This changes the candidate local total budget to at most 3 s per manager-bracketed capture, including cleanup, while retaining the 2 s read budget and 12 s aggregate. Conservative reservation may reject otherwise valid observations. No claim of enforced deadline: spawn, filesystem reads, kill, pipe close, parsing, scheduling and uninterruptible I/O can exceed it; external watchdog and qualified target remain necessary. Historic standalone d1_owned_supervisor.py is unchanged and not the active composition path. All eight findings remain open. No execution/import, publication or authorization change.

Next: integrate HeldSchedule with owned-cycle review; plan one incremental qualification.
