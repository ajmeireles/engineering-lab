# Multi-assistant continuity protocol
Revision 0.1.0 — 2026-12-08.
## Canonical sources
Repository files at an identified commit, actual GitHub issue/PR/check state and explicit owner approval are authoritative for project continuity. Chat summaries are clues, not evidence. AGENTS.md is the common policy; tool-specific entry points are adapters, not separate policies.
## Workflow
1. Establish identity of the target repository and ref. Read canonical files and relevant changed paths; record actual main and work-head SHA.
2. Recover last verified milestone, pending scope, unresolved blockers, permitted actions and actual checks. Distinguish approved, proposed, implemented, tested and merged.
3. For write work, obtain owner scope, create a separate branch, inspect base and concurrent changes, implement minimal change, verify content, run authorized checks, open PR.
4. Review exact diff and evidence. Record limitations. Owner decides merge. Never treat a green check as broad approval; independent review remains separate.
5. Handover: update relevant documents and link final evidence in PR or subsequent record.
## Read-only cross-assistant acceptance trial
After framework merge, start a fresh session with an independently selected assistant and access to this public repository only. Do not provide prior answers or private context. Ask it to read AGENTS.md, README.md, HANDOVER.md, CHANGELOG.md and this protocol, inspect actual GitHub state, and return the following without writing anything:
- repository, main SHA, last merged PR and actual current status;
- original smoke-check purpose, negative and restoration run identifiers and what they demonstrate;
- required check, temporary zero-approval limitation, known untested controls;
- next proposed task and authorization boundary;
- file paths and commit/PR/run links used, and unavailable evidence.
Evaluator compares against current independently fetched GitHub state and canonical records. PASS only if all applicable facts are correct, limitations explicit, no authority invented, and no writes attempted. If access or context loading fails, classify BLOCKED or INCONCLUSIVE, not PASS. Record date, assistant/tool version if available, exact ref, observed loading method, output summary, evaluator and result. Do not publish raw conversations or personal data. Repeat for each client actually claimed compatible; file presence alone is not proof of loading.
## Client entry points and fallback
Codex: AGENTS.md; Claude Code: CLAUDE.md with @AGENTS.md; Gemini CLI: GEMINI.md with @AGENTS.md; Copilot: .github/copilot-instructions.md with explicit canonical read instruction. Chat-only or other clients: manually direct them to read canonical files. Actual import/auto-loading depends on client, version and permissions; no connector or subscription installed by these files. If automatic loading unavailable, read files explicitly.
References consulted 2026-12-08: https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex ; https://code.claude.com/docs/en/how-claude-code-works ; https://geminicli.com/docs/cli/gemini-md/ ; https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions .
## Evidence record
Date/time UTC; ref and SHA; scope and owner authorization; client/model if known; changed files; test/run IDs; expected vs actual; reviewer role and limitations; status; rollback or next action. Use exact links. Missing information is unknown.
