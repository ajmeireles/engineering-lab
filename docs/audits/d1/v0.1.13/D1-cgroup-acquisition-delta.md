# D1 v0.1.8 — inactive acquisition increment

Predecessor v0.1.7, checkpoint 7670786890. Two new modules implement a candidate read-only cgroup snapshot and manager-bracketed observation; no native operations were performed. Existing parsers, bounded_output and stop_worker are reused. Both modules remain ENABLED=False. SYSTEMCTL_SHA256 is deliberately unset.

Remaining material limitations: manager binary/loader and bus peer provenance unqualified; path and pidfd acquisition are not atomic; mount identity is observational, not authentication; sequential reads are not atomic snapshots; no independent external deadline or qualified virtual-file EOF; manager absence may use a nonzero exit status on target and the current bounded_output rejects it (fail closed, target qualification required); no inner namespace observation, lifecycle composition, retained-child barrier, FD census, enforcement or integrated cleanup. No finding closed. No gate promotion.

Next: integrate the existing profiles into a single inactive lifecycle review, distinguish unsupported/unverified manager absence, and inspect only the resulting delta. No publication or execution without separate approval.
