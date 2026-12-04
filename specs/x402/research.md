# CONN-EMERALD-EXCHANGE-X402 — Research: where agent payments belong, and the wallet decision

Status: routing decided by this note; the wallet provider is decided (option C). Rows it supports: `CONN-EMERALD-EXCHANGE-X402-R008` to `R014` and `EMERALD-OPS-R015`.

## Question

The exchange connector is to become the ecosystem's universal trading platform: crypto spot beside the existing equities, prediction-market and derivatives backends, plus agent-to-agent payments and the agentic-wallet skill content, all behind one governed connector. Where does each part live, and is the working assumption (the exchange connector owns agent payments) correct?

## Routing decision

The assumption holds, with a narrow split. The ecosystem routing standard gives a connector "the behavior of one external system: its venue or API calls, mappings and MCP tools", and gives the shared transport, contracts and helpers to the SDK. Payments to another agent over a payment rail are the calls of external settlement systems, so they are connector behavior. The exchange connector already holds the pieces a payment needs and a second connector would have to copy: the kill switch, circuit breakers, staged execution policy (paper first), notional limits, the order admission and confirmation receipts, the wallet operation proof gate, and an audit trail.

| Part | Owner | Reason |
|---|---|---|
| Trading backends (equities, derivatives, prediction markets, crypto spot incl. the major-exchange backend) | emerald-exchange | One external venue per backend; orders only through the risk-guarded order tools. |
| Wallet and custody | emerald-exchange holds the provider seam and refuses key material in results; the key itself lives in a provider outside the connector (server-side wallet, remote signer or the ledger wallet) | The connector must call a wallet, not be one. Secrets resolve through the SDK secret facade, never through connector storage. |
| Agent payment rail (ledger rail, stablecoin rail, x402 and machine-payment schemes) | emerald-exchange for the calls, mappings and `payments` MCP tools; scion-sdk for the shared types and transport | Rail calls are connector behavior; the challenge, proof and header types, HTTP safety and credential facade already ship in the SDK and are reused, not copied. |
| Payment governance (limits, kill switch, breaker, approval threshold, paper-first, attribution) | emerald-exchange, one governor reused by every rail, trading and payments alike | The hardening already exists here; a second control set would drift. Approval itself is the arbora admission and confirmation step, which the governor calls. |
| Skills (payments, wallet, trading playbooks) | universal-skills owns skill content; the connector serves its own packaged skills and references the agentic-wallet skill | Skill content is not connector code. The standalone operator playbook for the third-party payment CLI stays in universal-skills as installation guidance and points here for governed agent payments. |
| Admission, auth, MCP serving, approvals UI | arbora | The one door; the connector does not serve itself to other callers. |
| Settlement facts, spend history queries, reasoning over payments | medulla | Records and queries; the connector writes `PaymentRecord` through the SDK adapter and stores nothing. |
| Views of balances and approvals | overstory, tuig, axil via arbora | Presentation only. |

Where the assumption is narrowed: scion-sdk is not told to own a payments connector. It owns only what two or more connectors share (types, transport, credentials). If a second connector ever needs a payment rail, the rail moves to the SDK as a shared capability and the exchange connector becomes its caller; the seams in R009 and R011 keep that move mechanical.

Cross-repo handoffs, each filed in the owner's own `specs/`: universal-skills (pointer in the payment CLI playbook, and the payments skill content standard), scion-sdk (any rail helper needed by two connectors), arbora (approval confirmation above `payments.approve_above`, already ARBORA-DATA-MARKET-R007).

## Why a native exchange backend (EMERALD-OPS-R015)

The CCXT backend already trades the major exchange through a generic adapter. A native backend earns its place only on a measured difference: a native sandbox, per-portfolio account scoping, the exchange's own order types and fee tiers, and one credential shared with the wallet provider. The row carries a value gate: if the parity matrix shows nothing CCXT cannot do, the row closes REJECTED and CCXT remains the only crypto path.

Client library constraint (measured): the optional extra `coinbase` pins `coinbase-advanced-py>=1.7.0,<1.8`. It resolves together with `websockets>=17.2`, which stays the repo pin. Releases 1.8.0 to 1.8.4 and 2.0.0rc1 require `websockets<14,>=12` and cannot resolve with it, so the cap is a known constraint. Version 1.7.0 covers the REST surface the row needs: accounts, products, candles, best bid and ask, market trades, market and limit order creation, order cancel, order read and list, fills, portfolios and portfolio breakdown. Its websocket client calls `websockets.connect(..., extra_headers=...)`, which `websockets` 17 rejects with a `TypeError` (the argument is `additional_headers`), so the backend uses REST only and no websocket market data. The row stays open: it also depends on EMERALD-OPS-R006 and R008 (receipts) and on the parity-matrix value gate, none of which are met.

## Wallet decision

Decided 2026-12-03 by the owner: option C, behind the R011 seam; D (remote signer) remains the self-custody follow-up.

Context: the third-party payment SDK's managed wallet bootstrap depends on a macOS launch daemon and the desktop keychain. The packaged runtime installs on Linux, but wallet setup is unimplemented there. The service host is Linux, so the payment lane is blocked until a wallet path is chosen.

| Option | What it is | For | Against |
|---|---|---|---|
| A. Keep the macOS managed wallet | Run the payment SDK wallet on a macOS host and call it from the connector | Upstream supported; self-custodial; no code change in the connector | Needs a macOS host kept running and reachable; a desktop-keychain secret is hard to automate and back up; a network hop from Linux with its own auth; ties a core lane to one machine |
| B. Linux source install with manual daemon | Build the SDK from source and wire the daemon by hand on Linux | Self-custodial on the existing host | Unsupported upstream: the owner carries every upgrade and the key custody design; the macOS keychain guarantees are not reproduced, so key-at-rest hardening is ours to invent |
| C. Server-side wallet from the exchange developer platform | A provider-managed agent wallet reached by API key, signing inside the provider; spend caps and allowlists enforced provider-side as well | Runs on Linux today; no key in the connector; the same credential family as the R015 backend; provider-side limits add a second line behind the governor; supports the x402 exact scheme | Custodial: the provider holds the keys and can freeze; vendor dependency; funds sit with a third party |
| D. Remote signer | A signing service the owner runs (threshold or HSM-backed) that the connector calls to sign an already-governed payload | Self-custodial and Linux-native; one signer shared across rails; clean fit for the provider seam of R011 | Most to build and operate; the owner owns signer uptime and key ceremony |

Option C in practice: a provider-managed server wallet (an EVM account signed inside the provider's secure enclave), reached with a Secret API Key and a Wallet Secret. The governor of R010 bounds every send before it reaches the provider, so custody risk is capped by `payments.limits` and a small float. Paper mode is the default. Both secrets live in OpenBao and are read only through `vault://` or `secret://` references (`payments.wallet.api_key_ref`, `payments.wallet.secret_ref`), never from the repository or an environment file; the key id (`payments.wallet.api_key_id`) is plain configuration. Option A is not a connector path, and B is rejected.

### Wallet provider API (checked 2026-12-03)

Sources, read on 2026-12-03 (recorded from documentation, no live call, no credential):

- OpenAPI document: https://docs.cdp.coinbase.com/api-reference/v2/cdp-api-v2.yaml (version 2.0.0, server `https://api.cdp.coinbase.com/platform`).
- Authentication: https://docs.cdp.coinbase.com/api-reference/v2/authentication
- Account reference: https://docs.cdp.coinbase.com/api-reference/v2/rest-api/evm-accounts/get-evm-account-by-address.md

Conformed (the earlier `/wallets/{id}` and `/sign` shapes were guesses and are removed):

| Use | Documented request | Documented response |
|-----|--------------------|---------------------|
| Address | `GET /v2/evm/accounts/{address}` | `{address, name, policies, createdAt, updatedAt}`; 404 `{errorType: not_found, errorMessage}` |
| Balance | `GET /v2/evm/token-balances/{network}/{address}` | `{balances: [{amount: {amount, decimals}, token: {network, symbol, name, contractAddress}}]}` |
| Sign | `POST /v2/evm/accounts/{address}/sign/transaction` body `{transaction}` | `{signedTransaction}` |
| Sign and send | `POST /v2/evm/accounts/{address}/send/transaction` body `{transaction, network}` | `{transactionHash}` |

Authentication: every request carries `Authorization: Bearer <JWT>` (EdDSA, kid = key id, claims `sub`, `iss: cdp`, `aud: [cdp_service]`, `nbf`, `exp` = nbf + 120, `uri: "METHOD host/path"` where the path includes `/platform`). Every POST also carries `X-Wallet-Auth: <JWT>` (ES256 with the Wallet Secret as base64 PKCS#8 DER; claims `iat`, `nbf`, `jti`, `uris`, and `reqHash` = SHA-256 hex of the body with keys sorted and compact separators), valid one minute; `X-Idempotency-Key` is optional. The bound test checks each of these.

Unverified, so the owner confirms them against a funded test account before setting `payments.live_opt_in` (live sends stay refused without it): (1) the documentation examples for the Wallet Secret disagree across languages (the JavaScript, Python and Go samples use ES256 over a PKCS#8 DER key, the Ruby, Java and C# samples differ); the Python sample is followed. (2) The balance endpoint lists only six networks; others return no balances. (3) The transaction passed to sign or send must be an already-serialised EVM transaction; building it for a stablecoin transfer belongs to the rail and is not covered by this row.

## Governance applied to payments

Every outbound value passes one governor: kill switch, execution stage (paper default), per-transaction and trailing-day limits from the audit trail, approval above a threshold, a circuit breaker on repeated rail failures, and attribution. The XRPL spend check becomes a client of that governor, so there is one set of limits and one halt for trading and payments.


## Temporary bridge: per-op numeric calls (EMERALD-OPS-R007)

The per-op fallback in `emerald_exchange/_engine.py::run_analysis` is a temporary bridge: the connected medulla client (3.3.5) serves each numeric op as its own method and does not yet publish `numeric.evaluate`. The fallback is removed when medulla publishes `numeric.evaluate`; there is no permanent fallback (hard cutover).
