# D3.16-K-R5 P1 — audit package v0.1.0
Date: 2026-12-12 UTC. Scope: static audit of the exact K-R4 to K-R5 delta and synthetic tests. Status: READY FOR OFFLINE REVIEW ONLY. This is review data, not authority to execute any operation.
 
Trusted governance base: d4d1960380982486c0a1272987e5efa15d345d97. Consult AGENTS.md and HANDOVER.md at that base. Coordination: Issue #10. Remediation authorization: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7659866107. Results receipt: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7659990008. PO explicitly authorized publication of the delta and synthetic tests for Microsoft 365 Copilot audit, conditional on security screening and preserving all gates.
 
## 1. Review material
Read all seven files below from the same commit as this index. The test scripts are stored as .py.txt for static inspection only; their contents are identical to the original .py files. No full candidate, builder, raw environment/credential material, or complete ZIP is published.

| File | Bytes | SHA-256 of exact published bytes | Git blob SHA |
| --- | ---: | --- | --- |
| [K-R4-K-R5-delta.txt](K-R4-K-R5-delta.txt) | 19859 | 7dc1db5c663ae1478400eb059368398d5653fa9d70617cb99468a42a53b5f434 | 66588f8fd777529fc9447524cc4c42e6af7ddb76 |
| [test_delta.py.txt](test_delta.py.txt) | 17851 | 19ae58771f185ad430d6f8d7f698210cdb16c171a73ca5755a981166dac37c8a | 0363b490909578e00913acd73c5ffe27376832df |
| [test_integration_delta.py.txt](test_integration_delta.py.txt) | 6074 | 51b0b8c7e9760cd0ac62e65cae086efcae5637cef5b819f5296fc4c8c8d0ed3f | 9c0d9472a09c96ed2f33208eb02e5d1e2c37b6bf |
| [test-results.txt](test-results.txt) | 2046 | f906629accedc7e95b500256ebf2e4f6bad22b7aa900c8edd03a2bb6be5338f9 | c48bc6f7519f73d7d3ee095b071a0cb2f745bc42 |
| [test-integration-results.txt](test-integration-results.txt) | 330 | a37e092878b5d6248a66e699ae1b4798802635dae0fea6afa99c6b8df8fc232f | 52ad28eca4cdf0a7bf7eeb9783650eb36b209827 |
| [test-interrupted-results.txt](test-interrupted-results.txt) | 2149 | 067301197b09d84a97f12099d6b24aea4ab26851ce5e22b208dd5d1045f680df | 0b47790ba5f0bdd5f192f69c7af820a512e37f8a |
| [build-reproducibility.txt](build-reproducibility.txt) | 107 | f7df815755292f50ae2cdbc9bb254c8bafe4cf6b9edb240b3dc5dc84ff321758 | 9c86be6a6e2cbce572f70955963c53a650f32d45 |

Original report: https://github.com/ajmeireles/engineering-lab/blob/c7a2007f563c7600f11116d3331aaffaf0b6ec27/docs/audits/D316-K-R5-P1-results-v0.1.0.md
Readiness and prior findings: https://github.com/ajmeireles/engineering-lab/blob/3406f513e0e203cbed33b19472e221450089a470/docs/audits/D316-P0-P1-READINESS-v0.1.0.md

## 2. Integrity and screening
Original local ZIP SHA256 ae1f1ed6a2bbb58b0049ef97e440660902bc6a8b9ab99479e6f276cf456d2c39; ZIP integrity and local manifest 10/10 PASS on 2026-12-12. Seven selected files equal the ZIP entries. Source and logs inspected; targeted patterns for literal GitHub PAT/token, private-key PEM, AWS key, bearer secret, email address and personal Unix/macOS home path did not match. Synthetic identities, reserved example IP addresses, token-format validators and generated ephemeral key operations are not live secrets. No redaction was necessary in these seven files; original bytes preserved. Screening is limited, not a guarantee of absolute absence of sensitive content. Public repository visibility means the material is publicly readable, not restricted to the named reviewer. No additional access grants.
The local full K-R4 and K-R5 candidates remain outside publication. Their recorded SHA256 values are respectively f251935779f6fd2c8ef671f391bc80bd48a367a9dafdb431d808cd286bbdc5da and 6e11f97f36acb78d4595eaa798f9ff8eec2b89257182a93466d2be7f1416fbbd.

## 3. Questions for reviewer
Assess the exact delta against P1-01 through P1-05: nested timers and deadline handling, partial/failed I/O without unsafe retries, strict lexical JSON and quota validation, fixed diagnostic labels, source pinning and adequacy of the actual test assertions. Examine security regressions and coverage gaps. Distinguish observed code from test claims, and original interrupted run from final results (56/56 and 5/5, separate suites). Full K-R4/K-R5 and builder not provided: do not claim independent whole-source equivalence, executable verification, runtime safety or reproduced tests. Cite exact file/line/hunk, severity, impact, remediations and only necessary tests. Use new finding namespace MS-KR5-P1, preserve all original F/T/R identifiers, and report actual model and independence limitations.
 
## 4. Governação
B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS, T16/QG11/QG12, prior P0 gates and all risks preserved; MS-C02 BLOCKED. K-R6 historical PASS setup-only, authorization consumed. No execution, authentication, inference, credentials, data from business tenant, PR, merge, CI, settings, permissions, installation or expenses authorized by this index. Reviewer returns findings in chat only. Coordinator and principal development suspended. Roadmap 12/22 and technical 10/11 indicative unchanged. No operational approval, no independent gate closure from publication.
