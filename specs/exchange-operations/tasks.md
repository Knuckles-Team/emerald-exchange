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
- [x] T024 [US1] EMERALD-OPS-R031 Declared effects and confirmation.
- [x] T025 [US1] EMERALD-OPS-R032 Live orders refused.
- [x] T026 [US1] EMERALD-OPS-R033 Durable kill switch.
- [x] T027 [US1] EMERALD-OPS-R034 Price and daily cap.
- [x] T028 [US1] EMERALD-OPS-R035 One declared surface for the entry point and the start command.
- [x] T029 [US1] EMERALD-OPS-R036 No start in a stage without the owner approval on record.
- [ ] T030 [US1] EMERALD-OPS-R037 Write the order machine.
  - Files: new: `emerald_exchange/order_machine.py`, new: `tests/test_order_machine.py`.
  - Outcome: The test must try every pair of state and event and an unknown status of each adapter.
  - Refusal triggers: ORDER_TRANSITION_REFUSED, ORDER_STATUS_UNKNOWN.
  - Accept: `pytest tests/test_order_machine.py::test_every_pair_of_state_and_event_is_legal_or_refused -q`.
- [ ] T031 [US1] EMERALD-OPS-R038 Write the stage machine.
  - Files: `emerald_exchange/risk_guards.py`, new: `tests/test_stage_machine.py`.
  - Outcome: The test must skip a stage, rise without an approval, with an open point, with both, and fall.
  - Refusal triggers: STAGE_UNKNOWN, STAGE_SKIP_REFUSED, STAGE_GRADUATION_UNMET, STAGE_APPROVAL_INVALID.
  - Accept: `pytest tests/test_stage_machine.py::test_a_stage_rises_by_one_step_with_an_approval -q`.
- [ ] T032 [US1] EMERALD-OPS-R039 Read without a venue.
  - Files: `emerald_exchange/exchange_operations.py`, new: `tests/test_market_read_tools_served.py`.
  - Outcome: The test must read from two venues, from one while the other is away, from none, and with a page mark.
  - Refusal triggers: provider_unavailable.
  - Accept: `pytest tests/test_market_read_tools_served.py::test_reads_work_without_a_venue_and_name_the_missing_one -q`.
- [ ] T033 [US1] EMERALD-OPS-R040 Answer in the form of the ledger.
  - Files: `emerald_exchange/payments/service.py`, new: `tests/test_payments_ledger.py`.
  - Outcome: The test must settle two payments, refuse one and read them in two pages.
  - Refusal triggers: n/a: the row states no refusal.
  - Accept: `pytest tests/test_payments_ledger.py::test_each_settled_payment_is_one_entry -q`.
