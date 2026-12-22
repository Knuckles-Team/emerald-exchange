---
name: emerald-exchange-xrpl-agent-wallet
skill_type: skill
description: >-
  Create and load an agent wallet on the XRP Ledger and sign with a plan-bound confirmation. Use when an agent needs an address or a signed transaction. Do NOT use to send value (use emerald-exchange-xrpl-payments).
license: MIT
tags: [emerald-exchange, xrpl, wallet, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---
# Emerald Exchange - XRPL Agent Wallet

Scope: agent wallets on the XRP Ledger. The seed lives in the secret store; tools return the address only.

## Tools
- `emerald_xrpl_wallet_create`: create a wallet and store its seed.
- `emerald_xrpl_wallet_load`: resolve a wallet reference to its address.
- `emerald_xrpl_sign`: preview (default) or sign a transaction.
- `emerald_xrpl_account_info`: read the ledger account.
- `emerald_xrpl_audit_trail`: attributed transactions of one address.

## Rules
- Every mutating tool previews first (`execute=false`) and returns a `plan_digest`.
- Execute only with a `confirmation` of that exact digest (`confirmed_by`, `confirmed_at_ms`, `plan_digest`); a different plan is refused with `SIGN_NOT_CONFIRMED`.
- The executing call also asks for a confirmation (the client's question, or `confirm=true`); the digest alone confirms nothing. Live (mainnet) is refused.
- Testnet is the default network. Mainnet needs a production opt-in row.
- Limits and the kill switch are set by the operator in configuration. Check them with `emerald_xrpl_spend_status`; never state a limit from memory.
