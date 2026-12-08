# Changelog

Chronological record of material changes. Use commit and PR links for exact provenance. Entries describe the contents of the version; verify integration and release status in GitHub rather than inferring it from an entry. Release dates and tags are assigned only after explicit approval.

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
