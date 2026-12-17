---
name: emerald-exchange-market-data
skill_type: skill
description: >-
  Read quotes (`emerald_exchange_get_quote`), OHLCV bars (`emerald_exchange_get_historical`), the backend list (`emerald_exchange_exchanges`), account balances and open positions on the active backend. Use for a current quote, history or equity. Do NOT use for Alpaca feed-labelled pages (emerald-exchange-stock-reference) or orders (emerald-exchange-order-execution).
license: MIT
tags: [emerald-exchange, market-data, quotes, ohlcv]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---
# Emerald Exchange Market Data

One read surface over every wired backend (paper, Alpaca, CCXT venues). Say which backend and mode
answered each read.

## When to use
- Latest quote (bid, ask, last, volume) of one symbol.
- OHLCV bars of one symbol for a period and interval.
- Which backends exist, which is active and in what mode.
- Equity, cash and buying power; open positions.

## When NOT to use
- Alpaca pages that need an explicit feed, adjustment and license tag: `emerald-exchange-stock-reference`.
- Exchange candles, FX, commodities, property: `emerald-exchange-multi-asset`.
- Order status or any order action: `emerald-exchange-order-execution`.
- Statement import and account snapshots: `emerald-exchange-account-intake`.

## Prerequisites & environment
Connect to the **`emerald-exchange`** MCP server. The active backend and mode come from the trading
configuration and default to the paper backend, which needs no credentials. Alpaca reads need the Alpaca
credentials in the operator configuration; provider reads need their provider key. Every tool here is
read-only and typed; there is no `action` argument. Never print a key.

## Tools
| Tool | Arguments | Returns |
|---|---|---|
| `emerald_exchange_exchanges` | none | `available`, `active`, `mode` |
| `emerald_exchange_get_quote` | `symbol` | `symbol`, `bid`, `ask`, `last`, `volume`, `timestamp` |
| `emerald_exchange_get_historical` | `symbol`, `period` (default `1y`), `interval` (default `1d`) | bars with `timestamp`, `open`, `high`, `low`, `close`, `volume` |
| `emerald_exchange_get_account` | none | `equity`, `cash`, `buying_power`, `margin_used`, `currency`, `exchange`, `account_id` |
| `emerald_exchange_get_positions` | none | positions with `symbol`, `qty`, `avg_entry_price`, `current_price`, `unrealized_pnl`, `side` |

## Procedure
1. Call `emerald_exchange_exchanges` first when the backend matters to the answer.
2. Read the quote or bars; quote the `timestamp` of what you report.
3. For account questions read `get_account` and `get_positions` together so equity and positions agree.

## Gotchas
- Paper mode returns simulated data. Never present it as a live price or balance.
- Period and interval strings follow the backend (for example `1mo`, `1d`, `1h`).

## Tools of this surface

- `emerald_banking_aml_screen`: Aml screen (emerald_banking). Banking kernels run by medulla. CONCEPT:EX-AHE.harness.ee-20.
- `emerald_banking_capital_ratios`: Capital ratios (emerald_banking). Banking kernels run by medulla. CONCEPT:EX-AHE.harness.ee-20.
- `emerald_banking_expected_loss`: Expected loss (emerald_banking). Banking kernels run by medulla. CONCEPT:EX-AHE.harness.ee-20.
- `emerald_banking_settlement_chain`: Settlement chain (emerald_banking). Banking kernels run by medulla. CONCEPT:EX-AHE.harness.ee-20.
- `emerald_crypto_arb_scan`: Arb scan (emerald_crypto). Crypto-native analytics and arbitrage. CONCEPT:EX-AHE.harness.ee-14.
- `emerald_crypto_cointegration`: Cointegration (emerald_crypto). Crypto-native analytics and arbitrage. CONCEPT:EX-AHE.harness.ee-14.
- `emerald_crypto_funding_rates`: Funding rates (emerald_crypto). Crypto-native analytics and arbitrage. CONCEPT:EX-AHE.harness.ee-14.
- `emerald_crypto_on_chain`: On chain (emerald_crypto). Crypto-native analytics and arbitrage. CONCEPT:EX-AHE.harness.ee-14.
- `emerald_crypto_whale_alerts`: Whale alerts (emerald_crypto). Crypto-native analytics and arbitrage. CONCEPT:EX-AHE.harness.ee-14.
- `emerald_derivatives_calibrate`: Calibrate (emerald_derivatives). SABR volatility surface + vol-arb. CONCEPT:AU-AHE.assimilation.decision-disti.
- `emerald_derivatives_implied_vol`: Implied vol (emerald_derivatives). SABR volatility surface + vol-arb. CONCEPT:AU-AHE.assimilation.decision-dis.
- `emerald_derivatives_smile`: Smile (emerald_derivatives). SABR volatility surface + vol-arb. CONCEPT:AU-AHE.assimilation.decision-distillat.
- `emerald_derivatives_vol_arb`: Vol arb (emerald_derivatives). SABR volatility surface + vol-arb. CONCEPT:AU-AHE.assimilation.decision-distill.
- `emerald_market_making_backtest`: Backtest (emerald_market_making). Market-making controller, fee model, and forensic screener. CONCEPT:EX-AHE.h.
- `emerald_market_making_brier`: Brier (emerald_market_making). Market-making controller, fee model, and forensic screener. CONCEPT:EX-AHE.harn.
- `emerald_market_making_fee`: Fee (emerald_market_making). Market-making controller, fee model, and forensic screener. CONCEPT:EX-AHE.harnes.
- `emerald_market_making_forensic`: Forensic (emerald_market_making). Market-making controller, fee model, and forensic screener. CONCEPT:EX-AHE.h.
- `emerald_market_making_pbo`: Pbo (emerald_market_making). Market-making controller, fee model, and forensic screener. CONCEPT:EX-AHE.harnes.
- `emerald_market_making_quote`: Quote (emerald_market_making). Market-making controller, fee model, and forensic screener. CONCEPT:EX-AHE.harn.
- `emerald_market_making_validate`: Validate (emerald_market_making). Market-making controller, fee model, and forensic screener. CONCEPT:EX-AHE.h.
- `emerald_signals_alpha`: Alpha (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each algorithm. CONCEP.
- `emerald_signals_distribution_shift`: Distribution shift (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each algo.
- `emerald_signals_fuse`: Fuse (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each algorithm. CONCEPT.
- `emerald_signals_insider_equilibrium`: Insider equilibrium (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each alg.
- `emerald_signals_pattern_classify`: Pattern classify (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each algori.
- `emerald_signals_profit_attribution`: Profit attribution (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each algo.
- `emerald_signals_regime`: Regime (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each algorithm. CONCE.
- `emerald_signals_surveillance`: Surveillance (emerald_signals). Signal generation and fusion. Epistemic-graph selects and runs each algorithm..
- `emerald_statarb_dynamic_beta`: Dynamic beta (emerald_statarb). OU statistical-arbitrage bands + dynamic-beta hedge. CONCEPT:EX-AHE.harness.ee.
- `emerald_statarb_ou_signal`: Ou signal (emerald_statarb). OU statistical-arbitrage bands + dynamic-beta hedge. CONCEPT:EX-AHE.harness.ee-29.
- `emerald_wallet_intel_exit_behavior`: Exit behavior (emerald_wallet_intel). Polymarket wallet-intelligence operations. CONCEPT:EX-AHE.harness.ee-27.
- `emerald_wallet_intel_rank_wallets`: Rank wallets (emerald_wallet_intel). Polymarket wallet-intelligence operations. CONCEPT:EX-AHE.harness.ee-27.
- `emerald_wallet_intel_smart_money_convergence`: Smart money convergence (emerald_wallet_intel). Polymarket wallet-intelligence operations. CONCEPT:EX-AHE.harn.
- `emerald_wallet_intel_wallet_profile`: Wallet profile (emerald_wallet_intel). Polymarket wallet-intelligence operations. CONCEPT:EX-AHE.harness.ee-27.
