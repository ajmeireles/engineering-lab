# Synthetic Task Summary CLI — Issue #6

Experiment under framework v0.2.0, not a new framework release. Baseline:
`619b7c79c7d366660478203587f0be5b5a526e5d`.
[Issue #6](https://github.com/ajmeireles/engineering-lab/issues/6) is the
source of truth for the ADR-006-01 architecture, C01–C04 clarifications,
owner decisions, checkpoint, test evidence and PR state. Architect: Gemini
(documentary design); developer: ChatGPT; independent reviewer: Microsoft Copilot
(owner-approved substitution for Claude in RH-006-02, free access only).
Do not infer completion from this file.

## Run (Python 3.9+, standard library only)

From the repository root:

```sh
python3 -m lab_tasks examples/task_items.json
python3 scripts/validate_framework.py
python3 -m unittest discover -s tests -v
```

Expected example stdout (one compact JSON line with final LF):

```json
{"total":3,"todo":1,"in_progress":0,"done":2}
```

Exactly one positional path; use `./-name.json` for a dash-prefixed filename.
Unknown flags (including `--help`), missing or extra arguments: exit 2,
`usage_error`. Successful execution: exit 0, empty stderr. Errors: empty stdout,
one sanitized English stderr line; exit 1 with `io_error` (missing/unreadable,
nonregular or over 1 MiB file), `encoding_error` (invalid UTF-8 or BOM),
`json_syntax_error` (invalid JSON, duplicate keys, nonstandard constants,
nesting above 64 levels or parser recursion limit), or `schema_error` (invalid data). No input values or
local absolute paths are echoed. The application reads at most 1 MiB + 1 byte;
no network or application-level persistence. Arbitrary OS memory termination
is not recoverable by this contract.

Input is a UTF-8 JSON array of objects containing only `id` and `status`.
IDs are nonempty unique strings without edge whitespace or unpaired surrogates;
exact Unicode equality, no normalization. Status is `todo`, `in_progress` or
`done`, case sensitive. Empty arrays are valid. Output key order is fixed.

## Evidence and continuity

T01–T14 are covered by unit/subprocess tests; T12 permission denial is simulated
portably, and FIFO is tested where supported. T15 is the unchanged framework
suite; T16 is the existing CI. T17 is a separate fresh-session handoff and T18
is independent review/owner validation, not unit tests. See Issue #6 and its
linked PR for actual outcomes and exact commit. No automatic native LLM context
loading or orchestration is established by this exercise.

Experiment change history: ADR-006-01 proposed by Gemini and approved with
C01–C04 by the Product Owner; implementation is isolated in the Issue #6 branch.
For resumption, read the trusted baseline AGENTS.md/HANDOVER.md and the latest
issue/PR checkpoint. Before integration, obtain independent review, resolve or
accept findings and obtain explicit owner merge authorization. Rollback before
merge: abandon draft; after authorized integration: reviewed revert PR.
