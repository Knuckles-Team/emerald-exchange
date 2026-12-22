---
name: emerald-exchange-xrpl-trading
skill_type: skill
description: >-
  Place and cancel native DEX offers, read the order book and swap through ledger paths on the XRP Ledger, with the engine's price impact in the preview. Use for XRPL trading. Do NOT use for plain payments (use emerald-exchange-xrpl-payments).
license: MIT
tags: [emerald-exchange, xrpl, dex, amm, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---
# Emerald Exchange - XRPL Trading

Scope: native DEX offers and path swaps.

## Tools
- `emerald_xrpl_offer_create`, `emerald_xrpl_offer_cancel`: place or cancel one offer.
- `emerald_xrpl_book_offers`: read the order book for one pair.
- `emerald_xrpl_amm_swap`: swap through ledger paths; refused with `NO_PATH` when none exists.
- `emerald_xrpl_offers`, `emerald_xrpl_spend_status`, `emerald_xrpl_halt`.

The preview carries `price_impact` from the engine when market statistics are given; without the engine only that field reports `engine_unavailable`.

## Rules
- Every mutating tool previews first (`execute=false`) and returns a `plan_digest`.
- Execute only with a `confirmation` of that exact digest (`confirmed_by`, `confirmed_at_ms`, `plan_digest`); a different plan is refused with `SIGN_NOT_CONFIRMED`.
- The executing call also asks for a confirmation (the client's question, or `confirm=true`); the digest alone confirms nothing. Live (mainnet) is refused.
- Testnet is the default network. Mainnet needs a production opt-in row.
- Limits and the kill switch are set by the operator in configuration. Check them with `emerald_xrpl_spend_status`; never state a limit from memory.
