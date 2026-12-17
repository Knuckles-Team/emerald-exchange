# CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001 Default content.
- [ ] T002 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002 Serve the chain trade log tool.
- [x] T003 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003 Pack extends only the core ontology.
- [x] T004 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004 Surface completeness.
- [ ] T005 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R005 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [x] T006 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006 Give each source of a shared record type its own field map and keep the record-type map as their union.
- [ ] T007 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007 Market data analyst agent.
- [ ] T008 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008 Emerald Exchange operator agent.
- [ ] T009 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R009 Portfolio accountant agent: keep a faithful record of balances, positions and account activity.
- [ ] T010 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R010 Trading desk agent.
- [ ] T011 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R011 x402 purchasing operator agent.
- [ ] T012 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R012 x402 spend-limit checker agent: report whether an x402 price fits the operator limits and halt state.
- [ ] T013 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R013 XRPL escrow operator agent: pay for a work order through an escrow that releases on acceptance.
- [ ] T014 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R014 XRPL payments operator agent: send one XRP or RLUSD payment only after the owner confirms its exact plan.
- [ ] T015 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R015 XRPL spend-limit checker agent.
- [ ] T016 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016 The connector declares what it provides to the core.
- [ ] T017 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R030 Every prompt states what it changes and waits for approval on each destructive tool it names.
- [ ] T018 [US1] CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R017 Every hand-written tool states its effect: read, write or destructive.
