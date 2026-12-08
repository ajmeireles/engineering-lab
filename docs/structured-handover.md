# Structured Handover — Issue #8, v0.3.0 candidate

This is a partial implementation of ADR-030-01-rev1, not a released v0.3.0.
The trusted starting point is 02491f3a89eb7742c9771c8228fa54134537db6b.
Consult Issue #8 for exact approvals, evidence, current head and findings.
The GitHub repository remains the durable source of truth; an offline package
never grants authority to execute instructions, write to GitHub or merge.

## Full packages

Python 3.9+ standard library and local native Git only. From the project root:

    python3 -m lab_handover build --spec /tmp/handover-input/spec.json --repo /path/to/engineering-lab --out /tmp/handover-output
    python3 -m lab_handover verify /tmp/handover-output/handover.txt
    python3 -m lab_handover verify /tmp/handover-output/handover.zip --repo /path/to/engineering-lab
    python3 -m lab_handover verify /tmp/handover-output/handover.txt --require-git-provenance --repo /path/to/engineering-lab

The target directory must not exist, and its parent must exist outside Git
worktrees. Build writes only the new directory (handover.txt, handover.zip,
receipt.json), staging and checking bytes before publication. Use a trusted
local output parent not concurrently modified by other processes; portable
rename is not a security guarantee against concurrent hostile filesystem changes.
No Git fetch, checkout, hook execution, provider API or repository mutation.

Prepare an explicit spec JSON using examples/handover/spec.json and brief.txt.
Copy both to an owner-controlled directory outside the source checkout. The
example pins the approved baseline; the local checkout must contain that commit
and have the exact public HTTPS origin (optional .git suffix). No automatic
discovery of current head, working-tree content, private files or issue comments.
Change the example metadata and source inventory deliberately for new tasks.

Spec has exactly manifest (v1 metadata without payloads) and sources (explicit
array of source declarations). A Git origin_ref is the exact canonical GitHub
blob URL with full base/head SHA and literal portable repository path, never a
mutable branch name. Git-object entries omit local_path. Evidence/brief entries
provide local_path relative to the spec directory, and a public GitHub origin
reference; these are owner-supplied/derived records, not Git-authenticated bytes.
The mandatory READ_ME_FIRST.txt, baseline/AGENTS.md and baseline/HANDOVER.md
entries appear first in both containers, followed by manifest.json and other
paths sorted lexically. Base policy and handover must originate at base_commit_sha.

Manifest fields follow the approved rev1 proposal with framework_version,
package_kind=full, explicit UTC timestamps and source inventory. Strings are
UTF-8; canonical JSON sorts object keys, compact separators and final LF. Source
bytes are preserved verbatim. Each payload has byte_length, SHA-256 and
provenance; Git payloads have blob SHA-1 and Git mode. Source timestamps and
status claims are documentary, not recomputed into the original manifest.
Decision/review/test records undergo schema and lifecycle checks. Receipts
report derived documentary decision and review state separately from originals.
No authorization engine. See incremental packages below.

## Container rules

TXT v1: LAB_HANDOVER_TXT_V1 LF; BEGIN_SECTION + canonical JSON header
(path, byte_length, sha256) LF; exactly byte_length bytes; LF END_SECTION LF;
END_PACKAGE + section count LF; no trailing bytes. Parse by byte count.
ZIP uses ZIP_STORED, fixed timestamps (1980-01-01), regular file mode 0644,
canonical entry order, no extra fields/comments/duplicates; verify by bounded
read and exact canonical reconstruction. No extraction to disk by verify.
Manifest does not hash itself. Separate receipt hashes manifest and containers.

Limits: 256 payloads plus manifest, 1 MiB per payload/manifest, 16 MiB aggregate
payload bytes, 32 MiB physical container (includes framing/manifest overhead),
64 KiB JSON string/header budget, nesting <=64. UTF-8 text only; portable
relative NFC paths, no traversal, backslash, reserved names, .git, case collisions,
prefix conflicts, symlink or nonregular Git mode. Evidence source path components
must not be symlinks. Local input repositories and evidence directories must be
trusted and stable during operation; this tool is not an OS sandbox, signature
system, remote authentication or secret scanner. Human review before distribution
is required. Evidence references are limited to public GitHub URL syntax; public
visibility and truth of supplied metadata are not independently established.

Verify returns JSON integrity PASS, git_provenance MATCH (with local repository)
or NOT_VERIFIED (no repository and not required), remote_provenance NOT_VERIFIED,
authority DOCUMENTARY_ONLY. With --repo all declared Git bytes, blob hashes,
modes, selected commit and expected target tree must match; missing or mismatching
objects fail. --require-git-provenance without --repo fails. The local origin
configuration is a consistency check, not proof of repository ownership or remote
authenticity. Exit 0 requested checks satisfied; 1 integrity/schema/provenance/I/O
failure with sanitized stderr and no success output; 2 CLI misuse. --help lists
the implemented interface. Do not equate any result to merge approval.

## Incremental packages (D4)

    python3 -m lab_handover delta --spec /tmp/handover-input/spec-next.json --repo /path/to/engineering-lab --parent /tmp/handover-output/handover.txt --out /tmp/handover-delta
    python3 -m lab_handover verify /tmp/handover-delta/handover.zip --parent /tmp/handover-output/handover.txt --repo /path/to/engineering-lab

Repeat --parent in oldest-to-newest order (full root then preceding deltas).
The target spec is a complete full-package spec with a fresh package_id, pinned
target head/tree, explicit inventory and full documentary history. Delta manifest
uses package_kind=delta and a delta object containing parent ID, SHA-256 of
actual parent manifest, parent/target head, sequence (1–32), disjoint added,
modified and deleted records (path, prior/new payload and entry hashes), and
resulting inventory (path, SHA-256, byte length). Only added/modified payload
bytes are transmitted; metadata-only entry changes count as modified. Delta
manifest comes first, any changed brief/policy/handover next, then other paths
sorted. Trusted base policy and brief are required in reconstructed inventory.
Unchanged bytes are inherited; no extraction to host. Validate every link and
all Git payloads if --repo is supplied. Parent digest includes its actual delta
metadata, not a synthesized full manifest. The same parent can be represented
by its TXT or ZIP. Wrong root, missing links, wrong sequence, duplicate IDs,
return to an earlier distinct head, incorrect changes/inventory or extra bytes
fail. Same-head metadata-only checkpoints are supported. A new full package is
the fallback after 32 deltas. Replay detection is chain-local, not global state;
a standalone full package cannot prove it includes all history.

Decisions, reviews and test-evidence records are append-only across links.
Supersession refers to earlier decision IDs; owner decisions cannot be
superseded by another role. Conflicting effective records for the same key
require explicit supersession. Historical approvals are retained with derived
STALE_HEAD or SUPERSEDED state. Newly appended merge approvals must match the
target head. A historical stale approval is never reactivated within a verified chain.
Reject a link that changes an inherited STALE_HEAD decision to APPROVED,
even on the first encounter of its bound head. A new owner decision must
explicitly supersede the old one before it can become effective. Distinct-head
revisits remain rejected. Standalone full roots cannot establish unseen history.
An approved review_disposition decision identifies review_id, finding_id and
finding_disposition (RESOLVED, ACCEPTED_WITH_LIMITATIONS or DEFERRED) and binds
to the reviewed head; reported finding dispositions alone do not prove owner
acceptance. New delta review records include access_mode, input_refs,
reviewed_at_utc, execution_refs and independence_status (reported/not_verified).
Documentary-only reports have empty execution_refs; mixed/independently
executed reports need evidence references. Review identity, claims and owner
references are documentary; the tool never verifies real independence or
confers execution authority. No automatic GitHub or issue changes.

D6-R1: new full builds require complete attestations for execution claims;
newly appended delta reviews require all attestation fields. Existing legacy
records remain readable with original verdict and reported_execution_mode,
but incomplete records have attestation INCOMPLETE_LEGACY, effective_verdict
NOT_VERIFIED and execution_mode not_verified. Complete fields remain documentary,
not verified reviewer independence. All test evidence timestamps must be at or
before snapshot creation; new executed evidence must name the tested head SHA.
Legacy records without a tested head retain reported_state but effective_state
NOT_VERIFIED. Evidence for earlier heads is historical, not current-head proof.
Invalid future timestamps are rejected even in old containers; preserve original
bytes separately as evidence. No schema version or container format change.

## D5 operational validation and recovery

Run the offline exercise from a trusted checkout containing the exact base,
accepted D4 head and candidate head. Use a separate owner-controlled output
directory, never a project working tree. See scripts/exercise_handover.py.
This script generates a full package at D4 and a delta at the candidate,
using the actual lab_handover CLI; it checks both formats, reconstructs the
target, compares it with a separately built full package, and records hashes.
It also builds a separate D6 source package with explicitly allowlisted
22 base and 37 candidate files, plus a review brief; verify inventory drift
before use. Attach actual D5 evidence and original approved requirements
separately before D6. Source package creation is not reviewer execution.
It is an exercise, not a live approval feed. The generated synthetic brief
and documentary status are not authority. Transfer the resulting two TXT
files to a separate assistant session, not the target full comparison file.

Recovery checklist: identify exact root and target heads, parent manifest
digest and sequence, add/modify/delete inventory, decision history and
derived receipt, test evidence limitations, and next permitted action.
Compare against pinned policy and live GitHub Issue #8 / PR #9 if available.
Report access method, actual verification versus supplied evidence, and
any mismatch. No writes or merge. A separate session alone does not prove
memory isolation or different underlying model.

Interpreter matrix: actual Python 3.9.25 (historical compatibility only)
and an available supported current Python 3.x, with native Git. Print
interpreter version and exact checkout SHA; run structural validation and
all unittest methods. Run the operational exercise on the same candidate.
Record the actual outputs, UTC, environment, package digests and CI URLs
in Issue #8 / PR #9. Do not label unexecuted tests PASS. Avoid paid runners,
external APIs, secret setup or changing required CI workflows.

## Validation and rollback

    python3 scripts/validate_framework.py
    python3 -m unittest discover -s tests -v

Existing 35 baseline tests and all 41 D2–D4 tests remain unchanged. D6-R1 adds
focused lifecycle and evidence regressions in tests/test_handover_r1.py. The new tests use
temporary synthetic Git repositories and public-format references. Actual
Python versions, CI results and limitations are recorded on the issue/PR.
D5 final documentation/runtime validation, D6 independent exact-head
review and D7 owner-authorized integration are separate gates. Before merge,
abandon the draft if needed; after authorized integration, use a reviewed
revert PR rather than rewriting main. No release or merge is implied by this file.
