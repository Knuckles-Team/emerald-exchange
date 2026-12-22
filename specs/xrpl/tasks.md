# CONN-EMERALD-EXCHANGE-XRPL — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [ ] T001 [US1] CONN-EMERALD-EXCHANGE-XRPL-R001 Agent wallet create, load and sign.
- [ ] T002 [US1] CONN-EMERALD-EXCHANGE-XRPL-R002 XRP and RLUSD payments.
- [ ] T003 [US1] CONN-EMERALD-EXCHANGE-XRPL-R003 Trust lines.
- [ ] T004 [US1] CONN-EMERALD-EXCHANGE-XRPL-R004 Escrow-gated work.
- [ ] T005 [US1] CONN-EMERALD-EXCHANGE-XRPL-R005 Native DEX and AMM market operations.
- [ ] T006 [US1] CONN-EMERALD-EXCHANGE-XRPL-R006 Account and portfolio queries.
- [ ] T007 [US1] CONN-EMERALD-EXCHANGE-XRPL-R007 Agent attribution and audit trail.
- [ ] T008 [US1] CONN-EMERALD-EXCHANGE-XRPL-R008 Spending-limit checks and kill-switch.
- [ ] T009 [US1] CONN-EMERALD-EXCHANGE-XRPL-R009 Safety defaults.
- [ ] T010 [US1] CONN-EMERALD-EXCHANGE-XRPL-R010 Resource serving.
- [ ] T011 [US1] CONN-EMERALD-EXCHANGE-XRPL-R011 Prompts.
- [ ] T012 [US1] CONN-EMERALD-EXCHANGE-XRPL-R012 Skills.
- [ ] T013 [US1] CONN-EMERALD-EXCHANGE-XRPL-R013 Ontology content.
- [x] T014 [US1] CONN-EMERALD-EXCHANGE-XRPL-R014 Land the payments stack on the scion-sdk 0.17 line over the overridden httpx: move the pins, add the uv override with its removal condition, relock and bind the tests.
- [x] T015 [US1] CONN-EMERALD-EXCHANGE-XRPL-R015 Digest is not a confirmation.
