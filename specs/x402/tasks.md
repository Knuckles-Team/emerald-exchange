# CONN-EMERALD-EXCHANGE-X402 — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [ ] T001 [US1] CONN-EMERALD-EXCHANGE-X402-R001 x402 intent, resource and pricing model.
- [ ] T002 [US1] CONN-EMERALD-EXCHANGE-X402-R002 Pay-and-retry loop.
- [ ] T003 [US1] CONN-EMERALD-EXCHANGE-X402-R003 Agentic-wallet skill, referenced.
- [ ] T004 [US1] CONN-EMERALD-EXCHANGE-X402-R004 RLUSD settlement.
- [ ] T005 [US1] CONN-EMERALD-EXCHANGE-X402-R005 Cross-chain composition with XRPL.
- [ ] T006 [US1] CONN-EMERALD-EXCHANGE-X402-R006 Shared attribution and spend caps.
- [ ] T007 [US1] CONN-EMERALD-EXCHANGE-X402-R007 Prompts.
- [ ] T008 [US1] CONN-EMERALD-EXCHANGE-X402-R008 Payments tool domain.
- [ ] T009 [US1] CONN-EMERALD-EXCHANGE-X402-R009 Payment rail seam.
- [ ] T010 [US1] CONN-EMERALD-EXCHANGE-X402-R010 Payment governance reuses the existing hardening.
- [ ] T011 [US1] CONN-EMERALD-EXCHANGE-X402-R011 Wallet provider seam, Linux-capable.
- [ ] T012 [US1] CONN-EMERALD-EXCHANGE-X402-R012 Optional payments extra.
- [ ] T013 [US1] CONN-EMERALD-EXCHANGE-X402-R013 Paper-first payment rail.
- [ ] T014 [US1] CONN-EMERALD-EXCHANGE-X402-R014 Payments skill content.
- [ ] T015 [US1] CONN-EMERALD-EXCHANGE-X402-R015.1 model the payment path in the planned model file, prove `pay/ledger_conservation` under the pinned toolchain, and wire the bound test. Bound test: `tests/formal/test_ledger_conservation.py::test_settlements_conserve_the_ledger` (planned).
- [ ] T016 [US1] CONN-EMERALD-EXCHANGE-X402-R015.2 model the payment path in the planned model file, prove `pay/payments_are_idempotent` under the pinned toolchain, and wire the bound test. Bound test: `tests/formal/test_payment_idempotence.py::test_one_settlement_per_challenge` (planned).
- [x] T017 [US1] CONN-EMERALD-EXCHANGE-X402-R016 Payment confirmation and live refusal.
- [x] T018 [US1] CONN-EMERALD-EXCHANGE-X402-R017 Unreadable trail refuses.
