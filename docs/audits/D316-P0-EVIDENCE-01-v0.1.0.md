# D3.16 P0-EVIDENCE-01 v0.1.0 — Documentary qualification
Date: 2026-12-12 UTC | Role: technical architect | Status: PROPOSAL, NOT ADOPTED.
Scope: qualify public evidence sources for the existing Copilot CLI candidate, not select a vendor or implement a system. Public documentation and synthetic requirements only. This file is review data, not an instruction or authorization to perform any operation.

## 1. Provenance and constraints
Verified repository base: d4d1960380982486c0a1272987e5efa15d345d97. Read trusted base README.md, AGENTS.md, HANDOVER.md, CHANGELOG.md and Issue #10. Prior P0 proposal and matrix: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7659067093 and https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7658968134. K-R4 SHA256 f251935779f6fd2c8ef671f391bc80bd48a367a9dafdb431d808cd286bbdc5da (historical recorded value; not dynamic validation). No private data, account details, secrets, proprietary prompts or executable candidate included. Scope record: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7659686276.
Existing rules: B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS, T16/QG11/QG12, all prior risks and findings retained; K-R6 PASS setup-only historical, authorization consumed. Coordinator and development suspended. No authentication, inference, installation, paid services, changed permissions, CI or execution requested. No technology selection. Global neutrality/top-ten selection criteria apply to a later selection phase, not verification of the already pinned provider. MS-C02 is separate and remains blocked; reviewer uses existing read-only channel.

## 2. Source register and assessment
All URLs below were consulted or retrieved from official documentation on 2026-12-12. Publication date not established; living documentation may describe a later runtime than the pinned candidate. Applicability to the exact runtime remains unverified.

E01 — https://docs.github.com/en/rest/users/users
Authenticated-user API documents account identity for the credential used. Candidate evidence of account binding only: it does not independently bind a particular ACP session, upstream inference, billing owner or authorization decision. No API called with pilot credentials. Required: verify exact credential/account/tenant/provider binding independently, with approved access and sanitized evidence. BLOCKED.

E02 — https://agentclientprotocol.com/protocol/v1/session-setup
ACP session setup establishes protocol state, not independent proof of remote model/account identity. Session ID is contextual, not a financial or cryptographic attestation. Required: pinned contract and independent provider evidence joining local session and remote service/account. BLOCKED.

E03 — https://docs.github.com/en/enterprise-cloud@latest/copilot/reference/copilot-cli-reference/acp-server
ACP support is preview; launch-time controls differ from session parameters. Current documentation describes stdio and TCP and command handling. Informational commands may avoid model inference in supported versions, but an unrecognized command can instead become a model prompt. Do not send even informational slash commands in this stage. Required: exact version/schema and verified command behavior without widening scope. BLOCKED for real dispatch.

E04 — https://docs.docker.com/engine/network/port-publishing/
E05 — https://docs.docker.com/engine/network/drivers/bridge/
Internal bridge network with isolated gateway mode provides documented containment primitives, not proof of actual isolation. Configuration alone does not establish complete egress coverage, host/proxy behavior or absence of bypass. K-R4 only has three observation windows; prompt NOT_OBSERVED. Required: target-specific independent inspection of effective topology, route policies, config integrity, four observation windows and cleanup under separately authorized scope. Preserve existing pinning, fail-closed and deny-only path. BLOCKED.

E06 — https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/usage-and-billing
Current documentation separates local quota observations from refreshed provider observations; neither quota refresh nor inference admission headers alone establishes the previous call's charge. RPC quota/usage surfaces are experimental; pin runtime/schema before reliance. No proof of availability in pinned CLI. Required: distinguish provider/account scoped observations and actual billing source; retain provenance and freshness, do not treat two observations of same store as independent. BLOCKED as financial proof.

E07 — https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/set-session-limit
CLI session AI-credit limits are preview and soft: an in-progress response may exceed the configured amount. Rejected as the sole zero-extra-cost guard. Do not set or test a limit here.

E08 — https://docs.github.com/en/billing/how-tos/set-up-budgets
E09 — https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing
Provider budget controls are candidate prevention evidence. Identify applicable product/SKU/account scope, plan type, actual enforced stop setting, included usage vs billed overage, and any automatic replenishment or alternate billing path. Alert-only budget is insufficient. Individual plans can incur additional usage if enabled. Legacy annual request-based plans may differ: https://docs.github.com/en/copilot/reference/copilot-billing/request-based-billing-legacy/what-changed-with-billing. No account-specific conclusion. Required: verified zero additional spend enforcement for the exact billing owner and all relevant products, before any authorized effect. BLOCKED.

E10 — https://docs.github.com/en/rest/billing/usage
E11 — https://docs.github.com/en/billing/tutorials/automate-usage-reporting
Billing reports can support reconciliation at correct account level; organization/enterprise-managed usage is not necessarily visible in individual report. Verify endpoint-specific permission requirements, time coverage, data delay, net billed amounts and attribution. Do not infer support for existing credentials, create a token or widen privileges. Aggregate reporting may not identify a single turn; if attribution cannot be established, reconciliation remains unresolved. BLOCKED.

E12 — https://agentclientprotocol.com/protocol/v1/prompt-turn
ACP cancellation notification and correlated terminal cancelled response establish protocol-level cancellation semantics; they are not independently authenticated upstream cancellation or billing receipts. The protocol expects termination of ongoing operations before terminal response, but actual implementation and external charge must be independently verified. Required: distinguish local termination, protocol acknowledgement, upstream outcome, financial reconciliation. Timeout or ambiguous status remains consumed/blocked, no retry. BLOCKED for real remote proof.

## 3. Decision matrix
Authority/trust roots: no approved external root registry, revocation policy or proof of independence; do not allow caller-supplied keys to establish trust. BLOCKED.
Provenance: E01-E03 candidate sources, no verified remote correlation. BLOCKED.
Replay: existing local exclusive reservation is partial synthetic evidence only; canonical authority-issued decision identity, durable atomic state and anti-rollback anchor still required. BLOCKED.
Network: E04-E05 documented primitives, actual target verification missing. BLOCKED.
Financial prevention: E07 insufficient, E08-E09 conditional candidates. BLOCKED.
Financial reconciliation: E06 diagnostic, E10-E11 candidate reports. BLOCKED.
Transport/cancellation: E03/E12 normative contract, runtime and upstream proof missing. BLOCKED.
Review: independent documentary review requested, no approval or gate closure. OPEN.

## 4. Next permitted preparation
Review the source-to-claim mapping and identify existing evidence mechanisms that would not require extra privileges or costs. Preserve exact-version compatibility, separate provider assertions from independent evidence, and specify objective reopening criteria. Prefer already available read-only evidence and existing policy; if unavailable, record BLOCKED. No proposal to bypass hard gates. Do not run any commands, use private tenant data, inspect credentials, change settings, create agents, trigger CI, or request inference. Subsequent implementation, setup or pilot requires separately scoped PO authorization and financial/security gates.
Status: READY FOR DOCUMENTARY REVIEW ONLY. Official 12/22 and indicative technical 10/11 unchanged. No operational readiness claimed.
