# Seam: stored activity and account record shapes

Provider: medulla MEDULLA-FINANCE-PRIMITIVES-R005.3.2
Consumer: emerald-exchange EMERALD-OPS-R016
Consumer: emerald-exchange EMERALD-OPS-R017
Consumer: emerald-exchange EMERALD-OPS-R018
Consumer: emerald-exchange EMERALD-OPS-R019
Consumer: emerald-exchange EMERALD-OPS-R020

## Wire shape

The five consumer rows are the broker connector side of the stored record shapes: their
record builders emit the `Activity` node shapes (and the account binding field) that the
provider row defines, and the declared source sync writes them through the connector's
`FinanceRecordPut` path. The engine's return-engine readers consume the records; the
position projection skips the four new kinds, so the ledger is unchanged. The connector
never redefines a shape: it fills the provider's fields from the venue statement.

## Refusal codes

The connector builders refuse malformed statement rows with an error payload and no
fabricated record; the engine readers own record-shape validation and refuse malformed
records with their own stable codes, which the connector does not mirror.

## Authoritative types

The provider row owns the `Activity` node and its four `activityKind` values
(`valuation`, `deposit`, `withdrawal`, `benchmark_level`) with `activityAccount`,
`activityPosition`, `activityTradeDate`, `recordSource`, `activitySession`,
`activityAmount`, `activityMarketValue`, `activityCurrency` and `activityPrice`, and the
readers in `crates/medulla-h-graph-gateway/src/graph_ops/finance_performance.rs` and
`finance_accounting.rs`. The connector builders live in
`emerald_exchange/performance_records.py`.

## Test vectors

`tests/test_performance_activity_records.py` (exists) replays the statement fixtures and
asserts the emitted fields against the provider row's lists; the served vectors are the
same fixtures on both sides.
