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
- The executing call also asks for a confirmation (the client's question, or `confirm=true`); the digest alone confirms nothing. Live (mainnet) is refused.
- Testnet is the default network. Mainnet needs a production opt-in row.
- Limits and the kill switch are set by the operator in configuration. Check them with `emerald_xrpl_spend_status`; never state a limit from memory.
