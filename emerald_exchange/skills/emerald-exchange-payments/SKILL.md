---
name: emerald-exchange-payments
skill_type: skill
description: >-
  Send agent-to-agent payments through the governed payments domain: paper first, per-currency limits, approval above a threshold and a halt switch. Use for any payment that is not an XRPL-only operation. Do NOT use to change limits; operators set them in configuration.
license: MIT
tags: [emerald-exchange, payments, governance, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---
# Emerald Exchange - Payments

Scope: the `payments` tool domain, one tool per operation.

## Tools
- `emerald_payments_send`: send on a named rail (`paper`, `ledger` or `stablecoin`); there is no default rail.
- `emerald_payments_get_balance`, `emerald_payments_get_spend_limits`, `emerald_payments_get_payment`, `emerald_payments_list_payments`, `emerald_payments_list_pending_approvals`: read-only.
- `emerald_payments_halt`: stop every outbound payment.

## Rules
- Paper mode is the default: a send returns a simulated receipt and signs nothing. Live needs `payments.mode` set to `live`, the `bounded_autonomous` stage and an operator opt-in; otherwise the send is refused with `PAYMENTS_LIVE_NOT_ENABLED`.
- A send above the approval threshold is held as a pending approval and needs a confirmation of its plan digest.
- Limits, the approval threshold and the breaker are operator configuration; read them with `emerald_payments_get_spend_limits`, never from memory.
- The agentic-wallet skill (`skill://x402-agentic-wallet`) is a referenced skill, not copied here.

## Tools of this surface

- `emerald_payments_get_balance`: Balance on a named rail (simulated unless live).
- `emerald_payments_get_payment`: One payment record by id.
- `emerald_payments_get_spend_limits`: Operator-configured limits, approval threshold, mode, stage and halt state.
- `emerald_payments_halt`: Stop every outbound payment (the shared kill switch).
- `emerald_payments_list_payments`: Recent payment records.
- `emerald_payments_list_pending_approvals`: Sends held for a confirmation of their plan digest.
- `emerald_payments_send`: Send a payment on a named rail. Paper by default; a send above the approval threshold needs a confirmation of .
- `emerald_x402_skill_freshness`: Skill freshness (emerald_x402). Buy a resource behind an HTTP 402 paywall. CONCEPT:EX-AHE.harness.ee-9.
