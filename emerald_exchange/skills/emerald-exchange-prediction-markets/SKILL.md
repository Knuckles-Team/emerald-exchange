---
name: emerald-exchange-prediction-markets
skill_type: skill
description: >-
  Find and read prediction markets and events on one venue: list, search or fetch by id with the `emerald_exchange_*_markets` and `emerald_exchange_*_events` read tools. Use when the agent needs a market id, status or outcome prices. Do NOT use for stock or crypto quotes (use emerald-exchange-market-data).
license: MIT
tags: [emerald-exchange, prediction-markets, events, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---
# Emerald Exchange Prediction Markets

Read-only access to prediction-market venues. No tool here places a bet or changes state.

## When to use
- Find the markets or events of a venue by text or status.
- Read one market or event by its venue id.

## When NOT to use
- Quotes and bars of tradable instruments: `emerald-exchange-market-data`.
- Placing a bet: the platform's risk-guarded order tools.

## Prerequisites & environment
Connect to the **`emerald-exchange`** MCP server. Every call needs `venue`; a venue that needs a key reads it from the operator configuration. Never print a key.

## Tools
| Tool | Key arguments | Returns |
|---|---|---|
| `emerald_exchange_list_markets` | `venue`, `status`, `limit`, `cursor`, `event_id` | markets and a cursor |
| `emerald_exchange_search_markets` | `venue`, `query`, `status`, `limit` | matching markets |
| `emerald_exchange_get_market` | `venue`, `market_id` | one market |
| `emerald_exchange_list_events` | `venue`, `status`, `limit`, `cursor` | events and a cursor |
| `emerald_exchange_search_events` | `venue`, `query`, `status`, `limit` | matching events |
| `emerald_exchange_get_event` | `venue`, `event_id` | one event |

## Steps
1. Find candidates with `emerald_exchange_search_markets` and the venue and query. Verify the response lists at least one market with an id, or report that none matched.
2. Read the chosen market with `emerald_exchange_get_market` and its `market_id`. Verify the market id in the response equals the one requested.
3. Read its event with `emerald_exchange_get_event` and the event id from the market. Verify the event lists the market.

## Failure recovery
| Failure | Cause | Recovery |
|---|---|---|
| Venue refused | The venue is not configured or its key is missing | Report the venue name and ask the owner to configure it |
| Empty search | The query does not match any title | Retry once with a shorter query, then report no match |
| Cursor repeats | The page size is larger than the venue allows | Lower `limit` and page with the returned `cursor` |

## Tools of this surface

- `emerald_prediction_markets_evaluate_event_arbitrage`: Evaluate event arbitrage (ee_prediction_markets). Prediction Markets operations.
- `emerald_prediction_markets_fetch_kalshi_orderbook`: Fetch kalshi orderbook (ee_prediction_markets). Prediction Markets operations.
- `emerald_prediction_markets_fetch_open_meteo_ensemble`: Fetch open meteo ensemble (ee_prediction_markets). Prediction Markets operations.
- `emerald_prediction_markets_fetch_polymarket_orderbook`: Fetch polymarket orderbook (ee_prediction_markets). Prediction Markets operations.
