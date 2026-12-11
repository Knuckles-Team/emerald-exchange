# Contract: finance return records

The seam between this connector's exchange read operations and the finance
return engine. Rows EMERALD-OPS-R016 to EMERALD-OPS-R020 write the stored
records; MEDULLA-FINANCE-PRIMITIVES-R005.3.2 defines the stored records the
return engine reads. This contract is the coverage the cross-repository
citations of those rows require.

Provider: emerald-exchange EMERALD-OPS-R016
Provider: emerald-exchange EMERALD-OPS-R017
Provider: emerald-exchange EMERALD-OPS-R018
Provider: emerald-exchange EMERALD-OPS-R019
Provider: emerald-exchange EMERALD-OPS-R020
Consumer: medulla MEDULLA-FINANCE-PRIMITIVES-R005.3.2

## Wire shape

The writers emit `Activity` nodes (R016 to R019) and one `Account` record
(R020), each carrying the fields the engine reads:

- `activityKind` is one of `deposit`, `withdrawal`, `valuation` or
  `benchmark_level`; the kind carries the sign of a cash flow, so a withdrawal
  amount stays positive and the engine turns it into a negative flow.
- `activityAccount` is the IRI of the provider account id, except
  `benchmark_level`, whose account is the literal IRI `account-benchmark` and
  which carries no currency.
- `activityPosition` is the IRI `account-cash` (deposits and withdrawals),
  `account-value` (valuations) or the benchmark name (benchmark levels).
- `activityTradeDate` is the statement row's event time, the read instant in
  UTC to the second, or the bar timestamp.
- Money is a decimal string, never a float on the wire: `activityAmount`
  (positive, deposits and withdrawals), `activityMarketValue` (account equity)
  and `activityPrice` (bar close). `activityCurrency` names the currency for
  the kinds that carry money.
- `recordSource` names the declared source and `activitySession` the session
  scope (`account`, the bar's session, else `regular`).
- `record_id` is the statement-row identity for deposits and withdrawals and a
  digest of tenant, account and instant for valuations, so a re-import or a
  re-read writes no second record.
- The `Account` record of R020 carries `accountBindingState` as the plain
  literal `verified` on the node `finance:Account:<account>`.

## Refusal codes

The writers refuse before any record exists, and no record is fabricated on a
refusal:

- A zero or non-finite cash amount refuses the statement as
  `Invalid CSV activity statement` without echoing a value (R016, R017).
- A non-Alpaca backend, a mode other than delta, a blank tenant, a missing
  account identity and a non-finite equity refuse the valuation read (R018).
- A benchmark name that is not an identifier, a blank tenant and a
  non-positive level refuse the benchmark read (R019).
- A missing account identity and a provider read failure refuse the account
  snapshot; an identity that is not a valid identifier refuses with
  `finance record name is not a valid identifier` (R020).

The engine's own refusals (an ineligible record window, an unverified binding
state) belong to MEDULLA-FINANCE-PRIMITIVES-R005.3.2 and its family; this
contract covers the written shape only.

## Authoritative types

The stored record shape is authoritative in medulla:
MEDULLA-FINANCE-PRIMITIVES-R005.3.2 defines the four `activityKind` values and
the fields each carries, and the eligibility cut (`ns <= as_of` and
`known_ns <= known_at`). This connector mirrors that shape in
`emerald_exchange/performance_records.py` (the pure builders
`cash_flow_record`, `valuation_record`, `benchmark_level_record` and
`account_binding_fields`) and declares the record types in
`emerald_exchange/connector_sources.py`. A shape change lands in medulla
first, then here.

## Test vectors

`tests/test_performance_activity_records.py` is the bound proof:

- `test_csv_deposit_rows_become_deposit_records` and
  `test_zero_cash_amount_is_refused` (EMERALD-OPS-R016)
- `test_csv_withdrawal_rows_become_positive_amount_withdrawal_records`
  (EMERALD-OPS-R017)
- `test_account_valuation_is_a_decimal_account_value_record` and
  `test_account_valuation_refuses_bad_backend_and_non_finite_value`
  (EMERALD-OPS-R018)
- `test_bars_become_account_free_benchmark_levels` and
  `test_benchmark_name_must_be_an_identifier_and_level_positive`
  (EMERALD-OPS-R019)
- `test_account_record_carries_a_verified_binding_state` and
  `test_account_without_a_valid_identity_gets_no_binding_state`
  (EMERALD-OPS-R020)
