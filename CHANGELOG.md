# Changelog

Chronological record of material changes. Use commit and PR links for exact provenance. Entries describe the contents of the version; verify integration and release status in GitHub rather than inferring it from an entry. Release dates and tags are assigned only after explicit approval.

## Unreleased — v0.3.0 candidate
- Issue #8 / ADR-030-01-rev1: structured handover, schema v1, pinned read-only Git sources, deterministic full TXT/ZIP, SHA-256 receipts and optional local Git provenance checks.
- Incremental TXT/ZIP packages: explicit add/modify/delete inventory, parent-manifest digest, ordered chain of up to 32 deltas and full fallback.
- Append-only documentary decision/review/test history across links, exact-head approval lifecycle and explicit owner disposition. No package grants execution or merge authority.
- Preserve the 35 earlier tests and the D2–D4 suite; consult PR #9 for actual exact-head validation, runtime matrix, transfer/recovery and reviewer evidence. No automatic provider orchestration.
- D5 adds a reproducible local exercise and recovery procedure; see docs/structured-handover.md and Issue #8. Candidate only, not a released version or owner merge authorization.

- D6-R1: reject stale approval reactivation, distinguish incomplete legacy review/test records, require complete new execution evidence and reject future test timestamps; preserve existing tests and add targeted regressions. See Issue #8 for review findings and exact-head evidence.

## 0.2.0
- Issue #4 / F3: exact-line structural checks, nonempty canonical policy sections, required literal rules, fixed adapter content and mutation regression tests.
- F5: trusted base review procedure and CODEOWNERS review-routing metadata; no repository settings or access changes.
- F7: native Claude Code and Gemini CLI imports; native Copilot instructions with explicit canonical policy reference. Provider runtime behavior remains unverified.
- Preserve the v0.1.0 history and both named CI checks. See the associated PR for exact evidence and integration status.

## 0.1.0
- Establish universal role, scope, privacy, cost, evidence and approval rules.
- Add Claude, Gemini and Copilot instruction adapters.
- Add issue and PR templates and a handover document.
- Add deterministic, dependency-free structure checks and negative/regression tests.
- Preserve the existing synthetic smoke workflow.
- No external LLM integration or paid service enabled.
- 2026-12-08: replace external checkout action with native Git after CI startup failure; retain failed attempt and successful rerun evidence in PR #3.
- 2026-12-08: record Claude's conditional independent review of the original reviewed head in PR #3; make handover and changelog state-neutral (F1) and record required check evidence (F2). Subsequent verification belongs to the PR.

## Previous baseline (2026-12-08)
- PR #1: initial synthetic smoke workflow, intentional negative check and restoration; merged with history preserved.
