# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- Each source of a shared record type declares its own field map (fx, commodity, real-estate, company, account valuation and benchmark sources); the record-type maps stay as their union (CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006).
- Moved to scion-sdk 0.17.

## [2.3.15] - 2026-12-03

### Fixed
- Server wallet provider now follows the provider's published API (account, token balances, sign and send transaction; Secret API Key bearer JWT plus Wallet Secret `X-Wallet-Auth` JWT on POST). Recorded fixtures are the documented examples; sources and date are in `specs/x402/research.md`. Live sends stay refused without `payments.live_opt_in`; unverified points are listed in research.md.
- Marked the per-op numeric fallback as a temporary bridge, removed when medulla publishes `numeric.evaluate`.

### Added
- `pyjwt[crypto]` in the `payments` extra; config `payments.wallet.api_key_id`, `payments.wallet.secret_ref`, `payments.wallet.network`.

## [2.3.14] - 2026-12-03

### Added
- Wallet provider seam (`payments.wallet_provider`): `server` (the provider-managed agent wallet, API key from an OpenBao reference, signing inside the provider) and `ledger`. Unset refuses every live send with `PAYMENTS_WALLET_UNSET`; no provider returns or logs key material.

## [2.3.13] - 2026-12-03

### Fixed
- XRPL resources are one `xrpl://{name}` resource template, so `resources/list` carries no live entry the SDK artifact capture rejects.
- Numeric kernels run on clients that serve each op as its own method, with the `compute:numeric` scope; `validate_returns` passes `purge_window` and `embargo`.
- The public spec test generates `status.json` with a Python version that has prebuilt wheels.

## [2.3.12] - 2026-12-03

### Added
- Optional `coinbase` extra (`coinbase-advanced-py>=1.7.0,<1.8`), also in `all`; the cap and the REST-only scope are recorded in the x402 research note.

### Changed
- Require scion-sdk 0.14.2.

## [2.3.11] - 2026-12-03

### Fixed
- The public spec test writes the generated `specs/*/status.json` with `pipelines-hook spec-status --write` before checking it; the documents stay untracked.

## [2.3.10] - 2026-12-03

### Added
- XRP Ledger tools (`emerald_xrpl_*`): agent wallets, XRP and RLUSD payments, trust lines, escrow-gated work, DEX offers and path swaps, account reads, attributed audit trail, spend status and halt. Every mutating tool previews first and executes only with a confirmation bound to the plan digest, through the governed write-back path. Testnet is the default; mainnet stays blocked without a production opt-in row.
- XRPL resources (`xrpl://docs`, `endpoints`, `fees`, `status`), prompts, skills and an ontology pack extending the core classes.
- x402 pay-and-retry (`emerald_x402`): price preview, RLUSD settlement with replay protection, one retry with the proof, a referenced agentic-wallet skill with drift check, and two prompts.
- Payments domain (`emerald_payments_*`): one typed tool per operation, a governor shared with the XRPL path (kill switch, per-currency limits, approval, breaker, attribution), a rail seam with a paper-first default, and a payments skill. The `payments` extra holds the optional libraries.
- Served market-read tools for prediction-market venues and orders, the wallet-operation write path, the chain-trade reader, banking kernels, debate and research-record writers.

### Changed
- Retired medulla kernels are bound to `numeric.evaluate` ops; distribution shift is served by `finance.distribution_shift`.
- Position sizing, pattern classification and profit attribution run in the engine; the local Kelly function is removed.
- `specs/*/status.json` is generated and no longer tracked.

## [2.3.9] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [2.3.8] - 2026-11-04

### Changed
- Imports `medulla` instead of `epistemic_graph` and requires `medulla[server]>=3.0.0`; the
  connector pack digest now matches the published engine (2.3.7 never reached PyPI).
- Spec templates are vended from pipelines into `.specify/templates/`.

## [2.3.7] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; migrate imports to `scion_sdk`.

## [2.3.6] - 2026-10-23

### Changed
- Requires `agent-connector-sdk>=0.4.1`; data sources are declared in code (`connector_sources`).

## [Unreleased]

## [2.3.3]

### Added
- `emerald_exchange_exchanges`: read-only per-operation tool listing the exchange backends, the active backend and its mode (EMERALD-OPS-R001).

### Added
- **Kyle insider/stealth surveillance signal (CONCEPT:EE-042).** `emerald_signals`
  action `surveillance` calls the engine `surveillance_risk` kernel (KG-2.20k,
  distilling arXiv:2605.27684) and returns informed-flow / detection-hazard /
  legal-risk scores, registering a discoverable `MicrostructureSignal` whose
  priors are written later by an `emerald_strategy` backtest (EE-033 loop).
- **Kyle legal-risk / adverse-selection gate (CONCEPT:EE-043).**
  `MarketMakingController.decide` always computes and surfaces
  `legal_risk_score`/`informed_share` and withdraws quotes above
  `MMConfig.legal_risk_max` (default 1.0 ⇒ behavior-safe no-op until tightened);
  `RiskGuard.evaluate_graduation` blocks stage promotion on `max_legal_risk`.
  Defensive detection + maker protection only; decision-only, never places orders.
- Documented previously-unregistered **CONCEPT:EE-038** (paper-first staged
  execution) in `docs/concepts.md`.

## [0.1.0] - 2026-05-23

### Added
- Initial release of emerald-exchange
- Exchange backend protocol with 5 implementations (Paper, Alpaca, CCXT, Freqtrade)
- 6 MCP tool domains (market-data, orders, portfolio, risk, signals, strategy)
- OS-5.1 financial hardening: Kelly criterion, circuit breakers, kill switch
- Full docs: index.md, overview.md, concepts.md (17 CONCEPT:EE-* IDs)
- Docker infrastructure (Dockerfile, compose.yml)
- Config-driven setup via `~/.config/agent-utilities/config.json`
