---
name: emerald-exchange-operations
skill_type: skill
description: >-
  Operate emerald-exchange through its governed MCP and Arbora capabilities, including emerald exchange kg ingestion, emerald exchange market data, emerald exchange order execution. Use when a request requires this provider's read, change, automation, ingestion, troubleshooting, or evidence workflows.
---

# Emerald Exchange Operations

Use the provider's governed MCP tools through Arbora delegation.

## Workflow

1. Establish the verified GraphSession and tenant before discovery or retrieval.
2. Discover the current condensed tool surface; never assume a stale tool name or schema.
3. Prefer read-only inspection first. For changes, present impact and use the provider's
   dry-run or preview mode when available.
4. Execute mutations as fenced WorkItems so retries remain idempotent and auditable.
5. Ingest source data only through the signed connector preset and ChangeEnvelope path.
6. Verify the durable result and its trace/evidence before reporting completion.

## Steps

1. Probe the tool surface with `emerald_exchange_exchanges`. Verify it returns the active backend and mode instead of an error.
2. Inspect before changing, using `emerald_exchange_get_positions`. Verify the current holdings are recorded before any change.
3. For an order change, state the impact and use `emerald_orders_submit` `{"symbol": "<symbol>", "side": "buy", "qty": 1}` only after the requester approves. Verify the response has `approved: true`.
4. For persistence use `emerald_ingest_snapshot` with `{}`. Verify the response has a non-null `ingested` count.
5. Re-read with `emerald_orders_status` `{"order_id": "<order_id>"}` and report ids. Verify the stored status matches the request.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Order response has `approved: false` | The risk guard rejected the order | Report the `reason`, and resubmit only with a smaller `qty` the requester approves |
| `ingested` is null | No medulla engine is reachable | Report nothing persisted and ask the operator to start the engine before calling `emerald_ingest_snapshot` again |
| Authentication error on a live backend | Exchange credentials unset | Report the missing variable, or use the paper backend by setting `trading.default_mode` to `paper` |

## Safety contract

- Never persist credentials, endpoints, raw personal identifiers, hostnames, or local paths.
- Resolve TLS trust and verification from environment/configuration; never hardcode bypasses.
- Treat unknown ACL, tenant, schema, or tool-contract state as a hard failure.
- Require explicit approval for destructive, externally visible, or irreversible actions.
- Keep runtime traces policy-scoped and privacy-sanitized.

## Specialized workflows

Read [the workflow catalog](references/catalog.md) only when the request needs a
provider-specific procedure, parameter map, script, or reference asset.

## Tools by task

Each task is a tool-use contract. The effect is `read`, `write` (changes only this connector's own state) or `destructive` (asks a person first).

### `emerald-screen-banking-risk`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_banking_aml_screen` | read | Screen an amount against a rule and its threshold |
| `emerald_banking_capital_ratios` | read | Compute capital ratios from capital and risk-weighted assets |
| `emerald_banking_expected_loss` | read | Compute the expected credit loss from default probability, loss rate and exposure |
| `emerald_banking_settlement_chain` | read | Describe the chain of banks from origin to beneficiary |

### `emerald-read-crypto-markets`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_crypto_funding_rates` | read | Get perpetual futures funding rates |
| `emerald_crypto_on_chain` | read | On-chain analytics (volume, active addresses) |
| `emerald_crypto_whale_alerts` | read | Detect large on-chain transfers |
| `emerald_crypto_cointegration` | read | Test cointegration between two crypto pairs |
| `emerald_crypto_arb_scan` | read | Cross-exchange arbitrage scanner |

### `emerald-debate-trade`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_debate_start` | read | Start a new debate on a trading hypothesis |
| `emerald_debate_submit_argument` | read | Submit a bull/bear argument to an active debate |
| `emerald_debate_record_round` | write | Write one debate round as a governed research record |
| `emerald_debate_history` | read | List past debates |
| `emerald_debate_risk_veto` | read | Risk officer vetoes the hypothesis (immediate rejection) |
| `emerald_debate_consensus` | read | Check debate consensus and determine outcome |

### `emerald-price-derivatives`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_derivatives_implied_vol` | read | Compute the SABR implied volatility for one strike |
| `emerald_derivatives_smile` | read | Compute the SABR volatility smile across strikes |
| `emerald_derivatives_calibrate` | read | Fit the SABR parameters to a market smile |
| `emerald_derivatives_vol_arb` | read | Look for volatility arbitrage |

### `emerald-read-fundamentals`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_fundamentals_filings` | read | List a company's SEC filings |
| `emerald_fundamentals_full_text_search` | read | Search the text of SEC filings |
| `emerald_fundamentals_financials` | read | Read reported financial statements |
| `emerald_fundamentals_standardize` | read | Bring reported line items into one standard form |
| `emerald_fundamentals_mdna` | read | Read the management discussion of a filing |
| `emerald_fundamentals_risk_factors` | read | Read the risk factors of a filing |
| `emerald_fundamentals_forensic_screen` | read | Screen the accounts for warning signs |

### `emerald-store-snapshot`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_ingest_snapshot` | write | Store the account, positions and history as typed records |

### `emerald-keep-trading-journal`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_journal_record_strategy_card` | write | Store a strategy card |
| `emerald_journal_record_sentiment` | write | Store sentiment scores for a listing |
| `emerald_journal_record_geopolitical_risk` | write | Store geopolitical risk scores for a region |

### `emerald-test-market-making`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_market_making_quote` | read | Compute the intended quotes for one book update |
| `emerald_market_making_fee` | read | Venue fee for a fill; not served, the call is refused |
| `emerald_market_making_backtest` | read | Backtest the quoting on recorded data |
| `emerald_market_making_validate` | read | Compute performance and the deflated Sharpe ratio of a backtest |
| `emerald_market_making_pbo` | read | Estimate the probability that a backtest is overfit |
| `emerald_market_making_brier` | read | Score forecasts against outcomes (Brier) |
| `emerald_market_making_forensic` | read | Screen two years of accounts for warning signs |

### `emerald-place-order`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_orders_submit` | destructive | Submit an order (goes through risk guard) |
| `emerald_orders_status` | read | Get order status |
| `emerald_orders_cancel` | destructive | Cancel an existing order |

### `emerald-halt-trading`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_orders_halt` | write | Stop ALL new orders and payments at once. Cancels no open order |
| `emerald_payments_halt` | write | Stop every outbound payment and order at once (the shared kill switch) |
| `emerald_xrpl_halt` | write | Stop every outbound operation at once (the shared kill switch) |
| `emerald_orders_resume` | destructive | Lift the halt, so that orders and payments run again |

### `emerald-check-risk`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_risk_status` | read | Current risk status (halted?, drawdown, daily PnL) |
| `emerald_risk_limits` | read | Show current risk limits configuration |
| `emerald_risk_daily_loss_check` | write | Check daily loss against limits |
| `emerald_risk_drawdown_check` | write | Check portfolio drawdown against limits |
| `emerald_risk_kelly` | read | Compute a fractional Kelly stake |
| `emerald_risk_bayesian_kelly` | read | Beta-posterior Kelly sizing (engine-backed, uncertainty-aware) |
| `emerald_risk_empirical_kelly` | read | Compute a Kelly stake from realized returns by simulation |

### `emerald-read-signals`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_signals_regime` | read | Detect current market regime |
| `emerald_signals_alpha` | read | Generate alpha factors for a ticker |
| `emerald_signals_fuse` | read | Bayesian signal fusion seeded from KG-stored signal priors |
| `emerald_signals_pattern_classify` | read | Classify price patterns of a symbol |
| `emerald_signals_distribution_shift` | read | Test whether two samples differ |
| `emerald_signals_insider_equilibrium` | read | Model informed trading under changing legal risk |
| `emerald_signals_surveillance` | write | Compute surveillance scores for informed trading and store them |
| `emerald_signals_profit_attribution` | read | Split the return into allocation and selection effects |
| `emerald_statarb_dynamic_beta` | read | Estimate a hedge ratio that changes over time |
| `emerald_statarb_ou_signal` | read | Compute mean-reversion bands for a spread |

### `emerald-manage-strategy`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_strategy_list` | read | List stored strategies |
| `emerald_strategy_backtest` | write | Validate a return series and store the result |
| `emerald_strategy_export` | read | Export to PineScript/MQL5/TDX |
| `emerald_strategy_promote` | destructive | Promote strategy stage (draft->backtest->paper->live) |

### `emerald-profile-wallets`

| Tool | Effect | Purpose |
|---|---|---|
| `emerald_wallet_intel_wallet_profile` | read | Read the profile of one prediction-market wallet |
| `emerald_wallet_intel_rank_wallets` | read | Rank prediction-market wallets |
| `emerald_wallet_intel_smart_money_convergence` | read | Find markets where strong wallets agree |
| `emerald_wallet_intel_exit_behavior` | read | Read how a wallet leaves its positions |

### `emerald-apply-wallet-operation`

| Tool | Effect | Purpose |
|---|---|---|
| `wallet_operation_apply` | destructive | Apply one wallet operation through the SDK proof gate |
