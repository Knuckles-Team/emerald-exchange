# CONN-EMERALD-EXCHANGE-X402 — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-EMERALD-EXCHANGE-X402-R001` | `tests/test_x402_model.py::test_intent_resource_pricing_models` (planned) | The request, 402 payment requirement and payment proof validate as stable models. |
| T-002 | `CONN-EMERALD-EXCHANGE-X402-R002` | `tests/test_x402_pay_retry.py::test_pay_and_retry_loop` (planned) | The loop pays on the 402 requirement, retries once with the proof, and surfaces the resource or the refusal. |
| T-003 | `CONN-EMERALD-EXCHANGE-X402-R003` | `tests/test_x402_skill.py::test_coinbase_skill_reference_not_vendored` (planned) | The Coinbase agentic-wallet skill resolves as a reference; no upstream content ships in the package. |
| T-004 | `CONN-EMERALD-EXCHANGE-X402-R004` | `tests/test_x402_rusd.py::test_rusd_settlement` (planned) | The x402 payment settles in RLUSD through the XRPL path and reports the ledger result. |
| T-005 | `CONN-EMERALD-EXCHANGE-X402-R005` | `tests/test_x402_composition.py::test_wallet_signing_reuses_xrpl` (planned) | The x402 payment call enters the XRPL wallet and signing path; no second wallet exists. |
| T-006 | `CONN-EMERALD-EXCHANGE-X402-R006` | `tests/test_x402_risk.py::test_shared_attribution_and_spend_caps` (planned) | The x402 payment carries the XRPL attribution and refuses over the XRPL spending limit or kill-switch. |
| T-007 | `CONN-EMERALD-EXCHANGE-X402-R007` | `tests/test_x402_prompts.py::test_x402_prompts_list` (planned) | The x402 purchase and spending-limit-check prompts appear in the prompt listing. |
| T-008 | `CONN-EMERALD-EXCHANGE-X402-R008` | `tests/test_payments_tools.py::test_one_typed_tool_per_operation` (planned) | Every payments tool is listed once, reads are read-only, and a send reaches the active rail only through the governor. |
| T-009 | `CONN-EMERALD-EXCHANGE-X402-R009` | `tests/test_payment_rails.py::test_rails_register_and_send_names_rail` (planned) | Two registered rails (ledger and stablecoin) are listed, and a send names its rail explicitly. |
| T-010 | `CONN-EMERALD-EXCHANGE-X402-R010` | `tests/test_payment_governor.py::test_limits_halt_breaker_and_approval` (planned) | The governor refuses at the limit, on halt, on a tripped breaker and above the approval threshold, and the XRPL path now gives the same refusals through the same governor. |
| T-011 | `CONN-EMERALD-EXCHANGE-X402-R011` | `tests/test_payment_wallet_provider.py::test_unset_refuses_and_no_key_material_leaks` (planned) | With no provider set a send refuses; with a stub provider the address resolves and no key material appears in any result or log. |
| T-012 | `CONN-EMERALD-EXCHANGE-X402-R012` | `tests/test_payments_extra_optional.py::test_base_install_imports_without_payment_libraries` (planned) | A base install imports cleanly without the payment libraries and the payments tools refuse with the extra-missing code. |
| T-013 | `CONN-EMERALD-EXCHANGE-X402-R013` | `tests/test_paper_payment_rail.py::test_default_send_is_simulated` (planned) | The default send returns a simulated receipt with no signing and no network call, and live mode needs the stage and opt-in. |
| T-014 | `CONN-EMERALD-EXCHANGE-X402-R014` | `tests/test_payments_skill.py::test_payments_skill_lists_and_names_real_tools` (planned) | The skill resolves from the connector, names only registered tools, and the package holds no upstream skill text. |

## Negative and boundary cases

- Second 402 after the first retry: the loop stops and surfaces the refusal reason.
- Payment requirement names a non-RLUSD currency: the loop refuses.
- Upstream skill reference moves: the freshness check reports drift instead of serving stale content.
- Kill-switch active: the x402 purchase refuses before it pays.

## Quality and release proof

Repository pre-commit stage on changed files, the focused x402 tests against the fixture endpoint and the test network, `tests/test_public_specs.py`, and the spec-standard and spec-status checks from the pipelines hooks.

## Row test entries

- `CONN-EMERALD-EXCHANGE-X402-R016`: `tests/test_money_guards.py::test_a_payment_without_a_confirmation_is_refused` sees the three answers.
- `CONN-EMERALD-EXCHANGE-X402-R017`: `tests/test_money_guards.py::test_an_unreadable_trail_refuses` sees the refusal per rail.
- `CONN-EMERALD-EXCHANGE-X402-R015.1`: `tests/formal/test_ledger_conservation.py::test_settlements_conserve_the_ledger` (planned): the theorem checks against the current model content; a planted value-creating settlement is rejected with FORMAL_CHECK_FAILED.
- `CONN-EMERALD-EXCHANGE-X402-R015.2`: `tests/formal/test_payment_idempotence.py::test_one_settlement_per_challenge` (planned): the theorem checks against the current model content; a planted double settlement is rejected with FORMAL_CHECK_FAILED.


## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-EMERALD-EXCHANGE-X402-R015.1` | n/a: malformed model content is refused by the toolchain pin before any theorem runs | n/a: the theorem has no row dependency; the rows it proves own their inputs | n/a: the model proves the property over the posting order | n/a: a failed theorem fails the run; nothing partial lands | n/a: the check is deterministic over the model content | n/a: the check budget is set by the engine's formal-verification family | n/a: a CI and test surface with no tenant scope | CONN-EMERALD-EXCHANGE-X402-R015.1 (a behaviour change stales the verdict through the content-hash binding) |
| `CONN-EMERALD-EXCHANGE-X402-R015.2` | n/a: malformed model content is refused by the toolchain pin before any theorem runs | n/a: the theorem has no row dependency; the rows it proves own their inputs | n/a: the model proves the property over the pay and retry order | n/a: a failed theorem fails the run; nothing partial lands | CONN-EMERALD-EXCHANGE-X402-R015.2 (the retry is the idempotence subject itself) | n/a: the check budget is set by the engine's formal-verification family | n/a: a CI and test surface with no tenant scope | CONN-EMERALD-EXCHANGE-X402-R015.2 (a behaviour change stales the verdict through the content-hash binding) |
| `CONN-EMERALD-EXCHANGE-X402-R016` | CONN-EMERALD-EXCHANGE-X402-R016 (a confirmation argument other than true does not count) | n/a: the refusal needs no rail library | n/a: each call asks for itself | CONN-EMERALD-EXCHANGE-X402-R016 (a refusal precedes the rail call) | CONN-EMERALD-EXCHANGE-X402-R016 (a repeat without confirmation is refused again) | n/a: the limits are owned by the governor row | CONN-EMERALD-EXCHANGE-X402-R016 (a digest confirms nothing) | CONN-EMERALD-EXCHANGE-X402-R016 (the live settings have no effect) |
| `CONN-EMERALD-EXCHANGE-X402-R017` | CONN-EMERALD-EXCHANGE-X402-R017 (a negative or infinite total is refused) | CONN-EMERALD-EXCHANGE-X402-R017 (a missing trail reader refuses) | n/a: a read | CONN-EMERALD-EXCHANGE-X402-R017 (a failed read refuses the payment) | CONN-EMERALD-EXCHANGE-X402-R017 (a retry reads again) | n/a: the client timeout applies | n/a: no credential in the check | n/a: no persisted state |
| `CONN-EMERALD-EXCHANGE-X402-R010` | CONN-EMERALD-EXCHANGE-X402-R010 (an amount that is not finite and positive is refused) | CONN-EMERALD-EXCHANGE-X402-R010 (a missing trail refuses) | n/a: one process holds one governor | CONN-EMERALD-EXCHANGE-X402-R010 (a failed rail counts toward the breaker) | CONN-EMERALD-EXCHANGE-X402-R010 (a repeat is admitted or refused anew) | CONN-EMERALD-EXCHANGE-X402-R010 (the per-transaction and 24-hour limits bound the value) | CONN-EMERALD-EXCHANGE-X402-R010 (every served send asks for a confirmation) | CONN-EMERALD-EXCHANGE-X402-R010 (the halt is saved across restarts) |
| `CONN-EMERALD-EXCHANGE-X402-R011` | CONN-EMERALD-EXCHANGE-X402-R011 (a base URL without TLS is refused) | CONN-EMERALD-EXCHANGE-X402-R011 (an unset provider refuses) | n/a: a selection is a read of configuration | CONN-EMERALD-EXCHANGE-X402-R011 (a provider failure is surfaced without its body) | CONN-EMERALD-EXCHANGE-X402-R011 (a selection repeats with the same result) | n/a: the transport carries its own timeout | CONN-EMERALD-EXCHANGE-X402-R011 (the provider credential resolves through the secret facade) | n/a: no persisted state |
| `CONN-EMERALD-EXCHANGE-X402-R013` | CONN-EMERALD-EXCHANGE-X402-R013 (an amount above the simulated balance is refused) | n/a: the paper rail needs no library | n/a: the simulated ledger belongs to one process | CONN-EMERALD-EXCHANGE-X402-R013 (a refused send moves nothing) | n/a: a repeated paper send is a new send | n/a: no network call | CONN-EMERALD-EXCHANGE-X402-R013 (a live send is refused) | n/a: the simulated ledger is not persisted |
