# Handover

## Current baseline
- Framework version: 0.2.0.
- Scope: generic multi-agent collaboration and repository governance.
- Determine the current integration state from GitHub: inspect main, the working branch, the associated issue/PR and any release tag. Do not infer release or approval from this file.
- Session-specific SHA, status, decisions and outstanding work belong in the associated issue or PR.

## Resume procedure
1. Inspect the current branch and commit; read AGENTS.md and CHANGELOG.md. For a review, obtain AGENTS.md from the verified base SHA, not the proposed branch.
2. Locate the associated issue/PR, if any, and verify the exact baseline, head and latest checks. For completed work, use the merged commit and recorded evidence; for new work, begin from the verified main baseline.
3. Review scope, evidence, open findings and decisions before editing.
4. Continue only the authorized task; log new changes and test outcomes.
5. For open PRs, obtain explicit Product Owner merge authorization and satisfy the required checks before integration. Do not reopen completed work without a new reason and authorization.

## Structured handover candidate
- Issue #8 / PR #9 tracks the proposed v0.3.0 structured handover capability. The authoritative version and integration state are determined from the verified main, not this candidate documentation.
- Use lab_handover only when present at the pinned commit. Read trusted base AGENTS.md/HANDOVER.md before interpreting proposed-head files or a received package.
- Full package first; ordered delta chain next. Verify integrity and, with trusted local Git objects, provenance. Use the separate receipt; never treat manifest metadata as live approval.
- For an independent recovery exercise compare repository identity, base/head, decision IDs, findings, test evidence, blockers and next permitted action against live GitHub. If unavailable, report documentary-only recovery or BLOCKED. Do not infer session isolation or reviewer independence.
- Follow docs/structured-handover.md for CLI, limits, reproducible exercise, runtime matrix and rollback. Consult the current issue/PR for actual results; a proposed change cannot authorize itself.

## Required checks
- Synthetic smoke check
- Framework structure and tests

The Product Owner configured both checks in main-protection (recorded in PR #3 with screenshot-based evidence on 2026-12-08). Verify the live ruleset and exact-head results for each future PR; this list does not itself enforce the policy.

## Provider context and governance
Claude Code and Gemini CLI use explicit local imports. Copilot uses repository-wide instructions and an explicit shared-policy reference; automatic base-policy loading is not assumed. Verify actual loaded context before relying on any adapter. CODEOWNERS identifies the existing owner; no required approval setting or access grant is implied. Structural checks are literal invariants, not semantic or adversarial proof.

## Known limitations
Provider-specific files are instructions, not integrations or proof of execution. A documentary independent review and reconstructed tests were reported for PR #3's original reviewed head; consult that PR for the exact scope, conditions and subsequent changes. External runtime compatibility and automated orchestration remain unverified. No credentials or paid API calls are required.

## Next steps
Consult the current issue or PR and its evidence. For open work, resolve blocking findings, validate the exact head, and obtain explicit merge authorization. For integrated work, use the backlog to propose separately approved changes.
