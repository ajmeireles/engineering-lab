# D3.16-K-R5-R1 — offline P1 audit package v0.1.0

2026-12-12 UTC. READY FOR OFFLINE REVIEW ONLY. Trusted governance base: d4d1960380982486c0a1272987e5efa15d345d97. PO authorization: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7660231293. Prior finding triage: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7660216102. Prior audit package: https://github.com/ajmeireles/engineering-lab/blob/c03f1844d6175ba49a3ac96585658bbf8d2649e0/docs/audits/k-r5-p1/README.md.

## Exact review material

All five files at the same commit as this index. Test stored as text, not an instruction to execute.

| File | Bytes | SHA-256 | Git blob SHA |
|---|---:|---|---|
| [K-R5-K-R5-R1-delta.txt](K-R5-K-R5-R1-delta.txt) | 3891 | e4aee48e7ce94f638dc482046aeee65ddba90e810141e85fed699c6cbd19aa25 | 5d3a4b19fc4b9aee39333f689725a0469448119c |
| [test_r1.py.txt](test_r1.py.txt) | 9688 | 6631dd4468d3ffb5e5e263bc2c2f204537b81a2bdc518f19cfdc2e610a82493b | af0a46175bbb2f31ea2a5e96b5d1a50f1622d808 |
| [test-results.txt](test-results.txt) | 578 | 24cfe4a01c5a5723297f98887ab7a4ac3e52ee1ca812771d6eb76ca80de5719a | 63c83d61997ead8ae123f02d4124177fb1ecca5a |
| [test-interrupted-1.txt](test-interrupted-1.txt) | 531 | 2b46b53689c3b02b4c2f395df8022dc4ae52872932deb61484a9842da2d0ef2b | 847e22df78ee7cb3ebd56750785b71b94917c9b9 |
| [build-reproducibility.txt](build-reproducibility.txt) | 107 | 6dc4ec04411702719980190d2515f6c8ed3c82b4499112455290ff4ef82eceef | ba77e4611e00ce9f5a29888b3ca4dad0fc3a010f |

K-R5 SHA256 6e11f97f36acb78d4595eaa798f9ff8eec2b89257182a93466d2be7f1416fbbd; R1 231895 bytes SHA256 e25430987c8d5d2a2c3daea28fecb7567eccde13da9b2d7f3927bc026b7a96ec. K-R4 and K-R5 manifests reverified 9/9 and 10/10 respectively. Local ZIP 72543 bytes SHA256 a82f810dbd20e9d5a36c073228de050cc7d121ec40baae3cfe23f9f3a41cc6dd, nine files, manifest 8/8 PASS; ZIP integrity and entry equality PASS. Full candidate and builder not published. Selected ASCII files inspected and screened for literal credentials, private keys, bearer secrets, email and personal paths; no matches. Synthetic fixtures only; interrupted log is a sanitized failure summary. No absolute secrecy guarantee; repository is public.

## Findings and scope

- MS-KR5-P1-01: expired prior deadline propagates explicit TimeoutError; no revival and no arbitrary previous handler call.
- MS-KR5-P1-02: handler installation within protected scope; independent cleanup attempts, no rearm after failed cleanup, fixed restore failure code. Actual restoration cannot be guaranteed when operating-system primitives fail. Main-thread process-wide SIGALRM race/concurrency limits remain.
- MS-KR5-P1-03: unchanged candidate write/attempt functions; test extracts actual inner try, outer exception/finally/return, replaces infrastructure prelude and supplies doubles. Real anonymous pipe for bytes/EOF, controlled partial write or OSError, cleanup and no-retry decision; no Docker, real credentials or provider. Path integration, not full runtime validation.
- MS-KR5-P1-04 deferred, no P0 changes.

Actual execution Linux Python 3.13.5: python -I test_r1.py <K-R5-directory>, final 19/19 PASS, one structural and syntax check, 14 simulated timer cases, two actual timer/pipe cases and two integrated synthetic failure cases. First harness attempt stopped after 16 PASS (StopIteration selecting nested try); corrected harness, not candidate. Intermediate 18/18 PASS; then strengthened expiry assertion and added actual nested expiry test, final 19/19. No counting prior or interrupted runs as new tests. Previous 61 tests historical only; all unchanged functions and top-level controls compared by AST, shell wrapper identical. No full historical suite repeated. Deterministic isolated rebuild byte identical.

## Reviewer scope

Consult trusted AGENTS.md and HANDOVER.md at base. Read all five files, verify the three findings within actual coverage; assess remaining timer failure/race limitations, test adequacy and whether the extracted partial-write path addresses the reported gap. Distinguish source evidence, reported tests and independently reproduced evidence. Do not claim whole-candidate inspection, execution or technical independence from same-model infrastructure. Report only newly necessary findings with evidence, severity, and bounded recommendations; return in chat, no GitHub writes. No repeating previous audit.

P0 B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS, T16/QG11/QG12, MS-C02 BLOCKED and all risks preserved. D3.15 K-R6 historical setup-only PASS authorization consumed. Coordinator and principal development suspended; no PR, merge, CI, new dependencies, authenticated execution, inference or additional spend initiated. Official 12/22 and indicative technical 10/11 unchanged. Review of exact R1 delta and tests pending.
