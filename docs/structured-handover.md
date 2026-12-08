# Structured Handover — Issue #8, D2–D3 increment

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
Decision/review/test records undergo schema and basic reference checks only.
Full decision lifecycle, stale-head disposition and delta chain semantics are
reserved for D4; no authorization engine. The parent package/delta CLI is not
implemented or accepted in this increment.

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

## Validation and rollback

    python3 scripts/validate_framework.py
    python3 -m unittest discover -s tests -v

Existing 35 tests and named workflows remain unchanged. The new tests use
temporary synthetic Git repositories and public-format references. Actual
Python versions, CI results and limitations are recorded on the issue/PR.
D4 delta, D5 final documentation/runtime validation, D6 independent exact-head
review and D7 owner-authorized integration are separate gates. Before merge,
abandon the draft if needed; after authorized integration, use a reviewed
revert PR rather than rewriting main. No release or merge is implied by this file.
