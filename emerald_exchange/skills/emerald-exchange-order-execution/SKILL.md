---
name: emerald-exchange-order-execution
skill_type: skill
description: >-
  Read orders and the positions they change: `emerald_exchange_get_order_status`, `emerald_exchange_list_orders`, `emerald_exchange_search_orders`, `emerald_exchange_get_order` and `emerald_exchange_get_positions`. This connector is read-only; orders go through the platform's risk-guarded order tools. Do NOT use for quotes or history (use emerald-exchange-market-data).
license: MIT
tags: [emerald-exchange, orders, execution, risk]
metadata:
  author: Knuckles-Team
  version: '0.2.0'
---
# Emerald Exchange Order Status

Placing, modifying or cancelling an order changes exchange state, so it goes only through the risk-guarded
order tools, never through this connector's read tools. This skill covers the read side: what happened to an
order that was already submitted.

## When to use
- Report the status of an order by id: open, filled, rejected or cancelled.
- Report filled quantity, average price and fees.
- Show the positions after a fill.

## When NOT to use
- Submit, modify or cancel an order, or halt trading: the platform's risk-guarded order tools.
- Quotes and bars: `emerald-exchange-market-data`.

## Prerequisites & environment
Connect to the **`emerald-exchange`** MCP server. The active backend and mode come from the trading
configuration and default to the paper backend, which needs no credentials. Alpaca reads need the Alpaca
credentials in the operator configuration; provider reads need their provider key. Every tool here is
read-only and typed; there is no `action` argument. Never print a key.

## Tools
| Tool | Arguments | Returns |
|---|---|---|
| `emerald_exchange_get_order_status` | `order_id` | `order_id`, `status`, `filled_qty`, `average_price`, `fees`, `exchange`, `timestamp` |
| `emerald_exchange_list_orders` | `status`, `limit` | the orders the backend holds, as `records` |
| `emerald_exchange_search_orders` | `query`, `status`, `limit` | orders whose id, symbol or exchange contains the text |
| `emerald_exchange_get_order` | `order_id` | one order as `records`, with `source`, `as_of` and `session` |
| `emerald_exchange_get_positions` | none | positions with `symbol`, `qty`, `avg_entry_price`, `unrealized_pnl` |

## Procedure
1. Read the status with the exact id the order tool returned. Never guess an id.
2. Report the status words as the exchange gives them.
3. When a fill is reported, read the positions and show the change.

## Finding an order
When the id is not known, call `emerald_exchange_search_orders` with the symbol or exchange text, or `emerald_exchange_list_orders` filtered by `status`, then read the chosen order with `emerald_exchange_get_order`. These reads carry `as_of` and `session`; quote both.

## Gotchas
- A paper backend fills instantly and at simulated prices; state the mode with the result.
- Partially filled orders show `filled_qty` below the ordered quantity; do not call them filled.

## Tools of this surface

- `emerald_orders_cancel`: Cancel (emerald_orders). Order management with pre-trade risk validation. CONCEPT:EX-AHE.harness.ee-8.
- `emerald_orders_halt`: Halt (emerald_orders). Order management with pre-trade risk validation. CONCEPT:EX-AHE.harness.ee-8.
- `emerald_orders_resume`: Resume (emerald_orders). Order management with pre-trade risk validation. CONCEPT:EX-AHE.harness.ee-8.
- `emerald_orders_status`: Status (emerald_orders). Order management with pre-trade risk validation. CONCEPT:EX-AHE.harness.ee-8.
- `emerald_orders_submit`: Submit (emerald_orders). Order management with pre-trade risk validation. CONCEPT:EX-AHE.harness.ee-8.
