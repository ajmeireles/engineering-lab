# B-N01-20 — v0.4-design.2 | 2026-12-13 UTC
LOCAL / STATIC / NOT AUTHORIZED FOR EXECUTION

## Evidence and delta
Predecessor v0.4-design.1: 4/4 manifest entries reconfirmed; its 28 synthetic results are historical, not rerun. Baseline v0.2 commit 8f14a43214d1b49c13077c83aabe22719985a9ec, blob 2a494847ab042faf010feea1480d8aa281c5e615. v0.3 original not recovered; no certified v0.3 diff. Auditor v0.3 STATIC REVIEW FAIL remains authoritative. This package extends the design, not the probe implementation.

Historical inventory #27, https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7675182485 : runner image 20261129.29.1 Ubuntu 24.04.5, systemd 255.4-1ubuntu8.19, Python 3.12.3, cgroup2fs. No repeat inventory; authorization consumed. Historical version is not a guarantee of future runner identity. Inventory does not establish client-library availability or exact source parity of Ubuntu package.

## Retention mechanism: upstream v255 confirmed
Sources read 2026-12-13:
- https://github.com/systemd/systemd/blob/v255/src/run/run.c : `transient_unit_set_properties` requests AddRef when using a brokered bus; `--wait` uses the full bus rather than direct connection. `transient_service_set_properties` maps stdio to three distinct FDs for direct stdio mode and uses ExecStartEx when disabling environment expansion.
- https://github.com/systemd/systemd/blob/v255/src/core/dbus-unit.c : AddRef is a transient creation setting, not a regular exposed property.
- https://github.com/systemd/systemd/blob/v255/src/core/dbus-manager.c : creation applies properties, then tracks requesting sender when requested, before dispatching load queue; it rejects a non-pristine unit. This supports a reference during creation instead of a later RefUnit race.
- https://www.freedesktop.org/software/systemd/man/255/org.freedesktop.systemd1.html : public manager interfaces RefUnit/UnrefUnit/StartTransientUnit, job signals, unit and service interfaces.
- https://www.freedesktop.org/software/systemd/man/255/systemd-run.html : CLI lifetime and option semantics.

Decision proposed: prefer one existing, qualified brokered user-bus client whose reference remains live until terminal read and own-unit cleanup. Do not substitute separate short-lived busctl calls, a late RefUnit, or merely removing --collect. No direct or privileged bus fallback. Avoid writing a bespoke client until availability, provenance and equivalence are established. Ubuntu downstream source/patches, exact client package, transport, permission/no-prompt behavior and FD handling remain unverified. No new dependency or auth authorized.

## Adapter contract — static only
1. Verify all v0.2 pins, runner and manager generation, broker peer, identity, unique name absent before creation; subscribe before start if needed, set no interactive authorization; fail closed on ambiguity.
2. One creation request with AddRef and immutable exact security settings; job mode must not replace unrelated jobs. Preserve Type=exec, argv/environment expansion policy, clean env, three distinct stdio FDs, no extra inherited FDs; no change to confinement or limits. No retry. Bind the returned job, unit object and invocation; prevent stale or unrelated signals being accepted. A failed/ambiguous response may leave state: do not target unbound units; report cleanup unconfirmed.
3. Consume start job outcome and terminal service evidence on the same connection; validate identity and invocation continuity, inactive/success/1/0, exact streams, fixed canary contract, netns identity separately. Properties across interfaces are not an atomic snapshot by default: require consistency evidence, no restart and stable invocation. Timeouts/signals/manager disconnect block. Preserve original operation status and separate cleanup result.
4. Observe/stop only the same owned unit if needed; retain reference through this phase. Release only own reference and confirm absence independently; garbage collection may not be immediate, so unknown/remaining state blocks, no retry of start. Process cleanup qualification remains NO; manager absence is not process proof. Confirm synthetic canaries unchanged and remove own temporary directory. No guarantee after SIGKILL or runner loss.
5. Every failure path needs explicit ownership/stop/release/temporary cleanup behavior and bounded deadlines; the pure model only rejects bad success transcripts, does not implement failure cleanup. Keep v0.4-design.1 acceptance model as separate prior component.

## Lifecycle model
Eight ordered synthetic evidence phases: PREFLIGHT, CREATE, START, TERMINAL, STOP, RELEASE, ABSENCE, TEMP_CLEANUP. Exact keys, boolean types, rc/stderr, binding consistency; no host calls. Binding token is a placeholder for future evidence, not proof of actual identity. Tests cover each missing phase, extra field, failed predicate, nonzero rc, stderr, false-as-int rc, inconsistent identity, premature release and duplicate creation. 71/71 passed. This is a new synthetic model test, not a test of systemd, Bash, candidate, launch adapter or operational security. No integration with design.1 acceptor performed.

## Acceptance and next action
Submit design.1 and design.2 for focal independent review of retention feasibility, lifecycle completeness, source claims, equivalent confinement, failure paths and remaining gaps. No new workflow generated: qualified existing client and downstream parity are blockers to implementation. All AUD findings remain OPEN. QP-01A COMPLETE static historical; QP-01B–I NOT AUTHORIZED; F01–F08 and CODE-04B-F01–F05 OPEN; B02/B03 BLOCKED B04 PASS WITH LIMITATIONS; I/H/IS, QG, BR, R, IC-R, T16 unchanged. B-N01-20 BLOCKED, ISOLATION_QUALIFIED=NO, PROCESS_CLEANUP_QUALIFIED=NO. Official 12/22 and indicative 10/11 unchanged; Financial Master and Coordinator operational suspended. No publication, installation, agent auth, inference, new privilege or workflow/unit/payload execution. No additional cost initiated.
