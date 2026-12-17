# CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `emerald-exchange-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `emerald_exchange` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 2 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
pyproject.toml  existing
tests/test_default_content_surfaces.py  existing
emerald_exchange/mcp_server.py  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

The rows are delivered in place; the design is the caller chain below.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001`: console script emerald-exchange-mcp (pyproject.toml:61) -> emerald_exchange/mcp_server.py::mcp_server (mcp_server.py:160) -> get_mcp_instance (mcp_server.py:14) -> scion_sdk.mcp.server.create_mcp_server(content=ConnectorContent.for_package) at mcp_server.py:34 -> packaged skills and ontology under emerald_exchange/ served as skill:// and ontology:// resources.
2. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002`: (planned) console script emerald-exchange-mcp (pyproject.toml:61) -> emerald_exchange/mcp_server.py::mcp_server (mcp_server.py:160) -> get_mcp_instance (mcp_server.py:14) -> a new registrar for the chain trade tool in the registrars list (mcp_server.py:102, the list built at mcp_server.py:102-124 and served by analytic_tools.py::serve_analytic_actions at mcp_server.py:150) -> new tool chain_trades -> scion_sdk.adapters.evm_chain.EvmTrade (exists) and decode_trade_log (planned, SCION-SOURCE-INGEST-R005.14); skipped when EMERALD_CHAIN_RPC_URL is unset.
3. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003`: the `scion_sdk.connector` entry point `emerald-exchange-mcp` resolves to `emerald_exchange/__init__.py::connector`, which serves `emerald_exchange/ontology`, `emerald_exchange/prompts`, `emerald_exchange/skills` and the declarations of `emerald_exchange/connector_contracts.py`.
4. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007`: MCP `prompts/list` -> `emerald_exchange/prompts/emerald-exchange-market-data-analyst.json` served by the SDK from the package.
5. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008`: MCP `prompts/list` -> `emerald_exchange/prompts/emerald-exchange-operator.json` served by the SDK from the package.
6. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R009`: MCP `prompts/list` -> `emerald_exchange/prompts/emerald-exchange-portfolio-accountant.json` served by the SDK from the package.
7. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R010`: MCP `prompts/list` -> `emerald_exchange/prompts/emerald-exchange-trading-desk.json` served by the SDK from the package.
8. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R011`: MCP `prompts/list` -> `emerald_exchange/prompts/x402_purchase.json` served by the SDK from the package.
9. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R012`: MCP `prompts/list` -> `emerald_exchange/prompts/x402_spending_limit_check.json` served by the SDK from the package.
10. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R013`: MCP `prompts/list` -> `emerald_exchange/prompts/xrpl_escrow_work.json` served by the SDK from the package.
11. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R014`: MCP `prompts/list` -> `emerald_exchange/prompts/xrpl_payment.json` served by the SDK from the package.
12. `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R015`: MCP `prompts/list` -> `emerald_exchange/prompts/xrpl_spending_limit_check.json` served by the SDK from the package.

## Cross-repo seams

none
