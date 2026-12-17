# Emerald Exchange

[Pages](https://knuckles-team.github.io/emerald-exchange/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=emerald-exchange) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/emerald-exchange)](https://pypi.org/project/emerald-exchange/) [![License](https://img.shields.io/pypi/l/emerald-exchange)](LICENSE) [![CI](https://github.com/Knuckles-Team/emerald-exchange/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/emerald-exchange/actions/workflows/connector.yml)

Check accounts, positions, orders, quotes and price history across paper, Alpaca and crypto exchanges, and browse prediction markets.

## What you can ask

- What is my buying power and which positions am I holding right now?
- Give me the latest quote for AAPL and its daily bars for the last month.
- Search the prediction markets on a venue for events about interest rates.

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Emerald Exchange tools")`. Arbora serves this connector as the fleet server `emerald-exchange`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `emerald-exchange`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install emerald-exchange
emerald-exchange --transport stdio
```

## Example

Returns the balances and buying power of the active backend, which is the paper backend by default; nothing is traded.

```python
act(
    op="fleet.call",
    params={
        "server": "emerald-exchange",
        "tool": "emerald_exchange_get_account",
        "arguments": {},
    },
)
```

## Tools by purpose

27 tools; 27 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Account and positions | Read balances, open positions, account snapshots and valuations, and see which exchange backends are available. | none |
| Orders | List and search orders, and read one order or its status. | none |
| Quotes and price history | Read quotes, historical bars, dividends, news and benchmark index levels for a symbol. | none |
| Prediction markets | List, search and read prediction-market events and markets on a venue. | none |
| Company and activity records | Read company datasets, multi-asset provider records and validated statement rows. | none |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `FMP_API_KEY` | no | API key for company datasets. |
| `TWELVE_DATA_API_KEY` | no | API key for the Twelve Data price provider. |
| `DATABENTO_API_KEY` | no | API key for Databento market data. |
| `EDGAR_IDENTITY` | no | Name and email sent to SEC EDGAR when it is queried. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
