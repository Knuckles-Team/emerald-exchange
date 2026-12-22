# Usage — API / CLI / MCP

`emerald-exchange` exposes the same capability three ways: as **MCP tools** an
agent calls, as a **Python API** the operator import, and as a **cockpit CLI**. The complete
tool surface and architecture are in [Overview](overview.md).

## As an MCP server

Once [deployed](deployment.md), the server serves one tool for each operation.
Reads work against the in-process Paper backend with no configuration. Live orders
and payments are refused (`LIVE_CLOSED`), and every order passes the pre-trade risk
guard first.

| Tools | Switch | Purpose | Effects |
|---|---|---|---|
| `emerald_exchange_*` | always on | Quotes, history, account, positions, orders, markets and events of the configured venue | 27 read |
| `emerald_orders_*` | `ORDERTOOL` | Submit, cancel and check an order; halt and resume trading | 1 read, 1 own state, 3 destructive |
| `emerald_risk_*` | `RISKTOOL` | Risk status, limits and position sizes | 5 read, 2 own state |
| `emerald_signals_*` | `SIGNALTOOL` | Regime, alpha and surveillance signals | 7 read, 1 own state |
| `emerald_strategy_*` | `STRATEGYTOOL` | List, export, backtest and promote strategies | 2 read, 1 own state, 1 destructive |
| `emerald_crypto_*` | `CRYPTOTOOL` | Funding rates, whale alerts, arbitrage scan | 5 read |
| `emerald_derivatives_*` | `DERIVATIVESTOOL` | SABR volatility | 4 read |
| `emerald_market_making_*` | `MARKET_MAKINGTOOL` | Quoting policy, fees and backtests | 7 read |
| `emerald_statarb_*` | `STATARBTOOL` | Statistical arbitrage signals and hedge ratios | 2 read |
| `emerald_prediction_markets_*` | `PREDICTION_MARKETTOOL` | Order books and event arbitrage of prediction markets | 4 read |
| `emerald_fundamentals_*` | `FUNDAMENTALSTOOL` | Company filings and financial statements | 7 read |
| `emerald_wallet_intel_*` | `WALLET_INTELTOOL` | Behavior of public trading wallets | 4 read |
| `emerald_debate_*` | `DEBATETOOL` | A debate about a trade between agents | 5 read, 1 own state |
| `emerald_banking_*` | `BANKINGTOOL` | Bank risk figures | 4 read |
| `emerald_journal_*` | `JOURNALTOOL` | Trading journal | 3 own state |
| `emerald_ingest_snapshot` | `KG_INGESTTOOL` | Store a trading snapshot in the graph | 1 own state |
| `emerald_payments_*` | `PAYMENTSTOOL` | Payments, spend limits and approvals | 5 read, 1 own state, 1 destructive |
| `emerald_x402_*` | `X402TOOL` | Pay for a web resource over x402 | 2 read, 1 destructive |
| `emerald_xrpl_*` | `XRPLTOOL` | XRP Ledger wallets, offers, escrows and trust lines | 10 read, 1 own state, 13 destructive |
| `wallet_operation_apply` | `WALLET_OPERATIONTOOL` | Apply one planned wallet operation | 1 destructive |

Every destructive tool asks for a confirmation before it acts.

Example agent prompts that map onto these tools:

- *"Get the latest quote for AAPL"* → `emerald_exchange_get_quote`
- *"What position size does Kelly suggest for this trade?"* → `emerald_risk_kelly`
- *"Halt all trading now"* → `emerald_orders_halt` (the kill switch)
- *"Run a forensic screen on ticker XYZ"* → `emerald_fundamentals_forensic_screen`

## As a Python API

The exchange backends are reached through the `create_backend` factory and the
`ExchangeBackend` protocol. Backends default to **Paper**, so the API is safe to
use with no credentials.

```python
from emerald_exchange.backends import create_backend, TradingMode

# Paper backend — fully self-contained, no credentials required
backend = create_backend("paper", mode=TradingMode.PAPER)
backend.connect()

# Reads
quote = backend.get_quote("AAPL")  # latest bid/ask/last
account = backend.get_account()  # cash, equity, buying power
positions = backend.get_positions()  # open positions
```

Validate an order against the risk guard before submission:

```python
from emerald_exchange.risk_guards import RiskGuard

guard = RiskGuard()
decision = guard.pre_trade_check(
    symbol="AAPL",
    side="buy",
    quantity=10,
    price=quote.last,
    account=account,
)
print(decision)  # approved with limits, or blocked with a reason
```

Switch to a live venue by selecting its backend and supplying credentials via the
`trading` config block (see the [Configuration schema](config_schema.md)):

```python
backend = create_backend(
    "alpaca",
    {"api_key": "...", "secret_key": "..."},
    mode=TradingMode.PAPER,  # Alpaca paper trading is free
)
```

## As a CLI

The **cockpit** (`emerald-cockpit`) is a GUI-free, read-only trading cockpit. It
renders a structured snapshot — engine status, account and positions, risk
(kill-switch / drawdown / daily-loss), watchlist quotes, and recent signals — as a
plain-text or `rich` table. It is offline-safe: a missing engine renders
`engine: offline` and a backend error renders an empty panel rather than raising.

```bash
emerald-cockpit                     # render the current cockpit snapshot
```

The MCP server itself is launched with `emerald-exchange-mcp` and the A2A agent
server with `emerald-exchange-agent` — both are covered in [Deployment](deployment.md).
