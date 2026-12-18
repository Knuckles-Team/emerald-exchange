# EMERALD-OPS — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [ ] T001 [US1] EMERALD-OPS-R001 Read-only exchange operations are per-operation tools.
- [x] T002 [US1] EMERALD-OPS-R002 Fleet name.
- [x] T003 [US1] EMERALD-OPS-R003 Alpaca account reads retain provider identity and fail closed.
- [x] T004 [US1] EMERALD-OPS-R004 Declare an Alpaca account snapshot source.
- [ ] T005 [US1] EMERALD-OPS-R005 Prediction-market and order read tools for arbora.
- [ ] T006 [US1] EMERALD-OPS-R006 Order routing requires the arbora confirmation receipt.
- [ ] T007 [US1] EMERALD-OPS-R007 Quant analysis bindings use numeric.evaluate.
- [ ] T008 [US1] EMERALD-OPS-R008 Order routing requires an admission receipt.
- [ ] T009 [US1] EMERALD-OPS-R009 Pattern and attribution actions call the engine.
- [ ] T010 [US1] EMERALD-OPS-R010 Research record tools.
- [ ] T011 [US1] EMERALD-OPS-R011 Position sizing tool calls the engine.
- [ ] T012 [US1] EMERALD-OPS-R012 Distribution-shift analysis calls the engine.
- [ ] T013 [US1] EMERALD-OPS-R013 Banking kernels tool calls the engine.
- [ ] T014 [US1] EMERALD-OPS-R014 Served wallet operation tool composes the SDK proof gate.
- [ ] T015 [US1] EMERALD-OPS-R015 Major-exchange crypto backend beside CCXT.
- [x] T016 [US1] EMERALD-OPS-R016 Broker statement deposits are written as deposit records.
- [x] T017 [US1] EMERALD-OPS-R017 Broker statement withdrawals are written as withdrawal records.
- [x] T018 [US1] EMERALD-OPS-R018 Account value is written as valuation records.
- [x] T019 [US1] EMERALD-OPS-R019 Index bars are written as benchmark-level records.
- [x] T020 [US1] EMERALD-OPS-R020 The account record carries its binding state.
- [ ] T021 [US1] EMERALD-OPS-R021 Strategy-edge verdict tool action.
- [ ] T022 [US1] EMERALD-OPS-R022 Pairs cointegration analysis tool action.
- [ ] T023 [US1] EMERALD-OPS-R023 Risk-measures tool action.
- [x] T024 [US1] EMERALD-OPS-R024 One served tool surface for the console script and the packaged server.
- [x] T025 [US1] EMERALD-OPS-R025 Market and event reads work without a venue and name the venue per row.
- [x] T026 [US1] EMERALD-OPS-R026 An order names its mode: paper never reaches a live venue, live needs a human approval.
- [x] T027 [US1] EMERALD-OPS-R027 The payments list answers the ledger projection.
- [ ] T028 [US1] EMERALD-OPS-R028 The order lifecycle is one explicit machine with typed refusals.
- [ ] T029 [US1] EMERALD-OPS-R028.1 A paper order never reaches a live venue; a live order carries its approval (formal).
- [ ] T030 [US1] EMERALD-OPS-R029 The execution stage is one explicit machine; promotion is one guarded step.
- [ ] T031 [US1] EMERALD-OPS-R029.1 No stage is reached without an approved one-step promotion (formal).
- [ ] T032 [US1] EMERALD-OPS-R030 The kill switch is one explicit machine and resume needs approval.
