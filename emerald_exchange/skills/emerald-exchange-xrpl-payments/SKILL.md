---
name: emerald-exchange-xrpl-payments
skill_type: skill
description: >-
  Send XRP and RLUSD, manage trust lines and pay for work through escrow on the XRP Ledger, each with a preview and a plan-bound confirmation. Use for any outbound XRPL payment. Do NOT use for DEX trading (use emerald-exchange-xrpl-trading).
license: MIT
tags: [emerald-exchange, xrpl, payments, escrow, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---
# Emerald Exchange - XRPL Payments

Scope: XRP and RLUSD payments, trust lines and escrow-gated work.

## Tools
- `emerald_xrpl_send_xrp`, `emerald_xrpl_send_rlusd`: send value (RLUSD needs the destination trust line).
- `emerald_xrpl_trust_set`, `emerald_xrpl_trust_raise`, `emerald_xrpl_trust_remove`, `emerald_xrpl_trust_get`.
- `emerald_xrpl_escrow_create`, `emerald_xrpl_escrow_release`, `emerald_xrpl_escrow_refuse`, `emerald_xrpl_escrow_status`.
- `emerald_xrpl_balances`, `emerald_xrpl_escrows`, `emerald_xrpl_spend_status`, `emerald_xrpl_halt`.

## Rules
- Every mutating tool previews first (`execute=false`) and returns a `plan_digest`.
- Execute only with a `confirmation` of that exact digest (`confirmed_by`, `confirmed_at_ms`, `plan_digest`); a different plan is refused with `SIGN_NOT_CONFIRMED`.
- Testnet is the default network. Mainnet needs a production opt-in row.
- Limits and the kill switch are set by the operator in configuration. Check them with `emerald_xrpl_spend_status`; never state a limit from memory.

## Tools of this surface

- `emerald_xrpl_account_info`: Ledger account_info for one address.
- `emerald_xrpl_amm_swap`: Swap through ledger paths (a Payment with SendMax and Paths); refused with NO_PATH when none exists.
- `emerald_xrpl_balances`: XRP balance and trust-line balances for one address, from the ledger.
- `emerald_xrpl_book_offers`: Order-book offers for one pair.
- `emerald_xrpl_escrows`: Escrow objects owned by one address.
- `emerald_xrpl_halt`: Halt every outbound operation (the shared kill switch).
- `emerald_xrpl_offer_cancel`: Cancel one open DEX offer.
- `emerald_xrpl_offer_create`: Place a DEX offer (preview shows the engine's price impact when market stats are given).
- `emerald_xrpl_offers`: Open DEX offers of one address.
- `emerald_xrpl_sign`: Preview (default) or sign a transaction. A signature needs a confirmation of the plan digest.
- `emerald_xrpl_trust_raise`: Raise the limit of an existing trust line (preview first).
- `emerald_xrpl_trust_remove`: Remove a trust line by setting its limit to 0 (refused while a balance remains).
- `emerald_xrpl_trust_set`: Create a trust line with a limit (preview first).
- `emerald_xrpl_wallet_create`: Create an agent wallet; the seed goes to the secret store and only the address returns.
