# CONN-EMERALD-EXCHANGE-XRPL — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-EMERALD-EXCHANGE-XRPL-R001` | `tests/test_xrpl_wallet.py::test_wallet_create_load_sign_preview` (planned) | A wallet creates, loads by address reference, and signs only after a preview; auto-sign stays inside the approved scope on the test network. |
| T-002 | `CONN-EMERALD-EXCHANGE-XRPL-R002` | `tests/test_xrpl_payments.py::test_xrp_and_rusd_payments` (planned) | XRP and RLUSD payments report fee, destination and ledger result. |
| T-003 | `CONN-EMERALD-EXCHANGE-XRPL-R003` | `tests/test_xrpl_trust_lines.py::test_trust_line_lifecycle` (planned) | Trust lines set, raise, remove and read with current limit and balance. |
| T-004 | `CONN-EMERALD-EXCHANGE-XRPL-R004` | `tests/test_xrpl_escrow.py::test_escrow_release_refuse_expire` (planned) | The escrow releases on acceptance, returns on refusal and expires on timeout. |
| T-005 | `CONN-EMERALD-EXCHANGE-XRPL-R005` | `tests/test_xrpl_dex.py::test_dex_offer_and_amm_swap` (planned) | DEX offers and AMM swaps place, cancel and inspect after a preview. |
| T-006 | `CONN-EMERALD-EXCHANGE-XRPL-R006` | `tests/test_xrpl_account.py::test_account_and_portfolio_queries` (planned) | Account info, balances, trust lines, offers and escrow state read back as read-only tools. |
| T-007 | `CONN-EMERALD-EXCHANGE-XRPL-R007` | `tests/test_xrpl_attribution.py::test_source_tag_memo_audit_trail` (planned) | Every agent transaction carries the agent SourceTag and Memo and both read back into the audit trail. |
| T-008 | `CONN-EMERALD-EXCHANGE-XRPL-R008` | `tests/test_xrpl_risk.py::test_spending_limit_and_kill_switch` (planned) | Over-limit values refuse; the kill-switch stops all outbound operations and reports the halt. |
| T-009 | `CONN-EMERALD-EXCHANGE-XRPL-R009` | `tests/test_xrpl_safety.py::test_paper_testnet_default_and_production_refusal` (planned) | Paper or testnet is the default, signing previews first, and production calls refuse without the opt-in row. |
| T-010 | `CONN-EMERALD-EXCHANGE-XRPL-R010` | `tests/test_xrpl_resources.py::test_docs_endpoints_fees_status_resources` (planned) | Docs, endpoints, fee schedules and live status serve as resources; live entries refresh. |
| T-011 | `CONN-EMERALD-EXCHANGE-XRPL-R011` | `tests/test_xrpl_prompts.py::test_packaged_prompts_list` (planned) | The payment, escrow-gated work and spending-limit prompts appear in the prompt listing. |
| T-012 | `CONN-EMERALD-EXCHANGE-XRPL-R012` | `tests/test_xrpl_skills.py::test_xrpl_skill_packages` (planned) | The XRPL Agent Wallet, Payments and Trading skills resolve through the skill provider. |
| T-013 | `CONN-EMERALD-EXCHANGE-XRPL-R013` | `tests/test_xrpl_ontology.py::test_xrpl_ontology_pack` (planned) | The XRPL ontology pack certifies and publishes for Epistemic Graph ingest. |

## Negative and boundary cases

- Over-limit payment refuses before any signature.
- Kill-switch active: every outbound tool reports the halt.
- Production network selected without the opt-in row: the call refuses.
- RLUSD payment without the issuer trust line: the call refuses and names the missing trust line.
- Interrupted escrow: the funds stay escrowed, not lost.

## Quality and release proof

Repository pre-commit stage on changed files, the focused XRPL tests on the test network, `tests/test_public_specs.py`, and the spec-standard and spec-status checks from the pipelines hooks.

## Row test entries

- `CONN-EMERALD-EXCHANGE-XRPL-R015`: `tests/test_money_guards.py::test_a_plan_digest_alone_applies_nothing` sees no submit for a digest alone.
- `CONN-EMERALD-EXCHANGE-XRPL-R014`: `tests/test_xrpl_httpx_line.py::test_the_xrpl_json_rpc_client_round_trips_on_the_overridden_httpx_line` — parses pyproject.toml and uv.lock for the httpx override and the 0.29 line, drives the xrpl JSON-RPC client over httpx.MockTransport with a real account_info request and asserts the request envelope and the parsed result; `tests/test_xrpl_httpx_line.py::test_the_faucet_funding_post_runs_on_the_overridden_httpx_line` — runs the faucet funding post and its error path on the same line; `tests/test_scion_sdk_line.py::test_the_scion_sdk_line_is_served` — parses pyproject.toml and uv.lock for the 0.16 scion-sdk line and imports the SDK RefusalError.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-EMERALD-EXCHANGE-XRPL-R014` | n/a: the row reads a manifest, a lock and an in-process HTTP exchange; it takes no operator input. | n/a: the dependency set is fixed by pyproject.toml and the lock; an unsatisfiable resolution fails `uv lock` before any test runs. | n/a: resolution happens once at build time; the tests are serial reads and one in-process round trip. | n/a: the manifest and the lock resolve whole or not at all; a broken round trip fails the bound test. | n/a: reading the manifest and the lock is a pure read that repeats with the same verdict. | n/a: the round trip runs through `httpx.MockTransport` in process; it performs no network I/O and carries no timeout of its own. | n/a: the row holds no credential; the ledger endpoints and the secret facade remain the boundaries owned by `CONN-EMERALD-EXCHANGE-XRPL-R001` and `CONN-EMERALD-EXCHANGE-XRPL-R009`. | `CONN-EMERALD-EXCHANGE-XRPL-R014` fails when the scion-sdk pin, the httpx override or the lock line drifts from the declared one; dropping the override is the rollback once upstream lifts the cap. |
| `CONN-EMERALD-EXCHANGE-XRPL-R015` | CONN-EMERALD-EXCHANGE-XRPL-R015 (a digest of another plan is refused) | n/a: the check needs no dependency | n/a: the confirmation belongs to one call | CONN-EMERALD-EXCHANGE-XRPL-R015 (the check precedes every ledger call) | CONN-EMERALD-EXCHANGE-XRPL-R015 (a retry asks again) | n/a: no limit of its own | CONN-EMERALD-EXCHANGE-XRPL-R015 (neither digest nor auto_sign confirms) | n/a: no persisted state |
| `CONN-EMERALD-EXCHANGE-XRPL-R001` | CONN-EMERALD-EXCHANGE-XRPL-R001 (a transaction for another account is refused) | CONN-EMERALD-EXCHANGE-XRPL-R001 (an unknown wallet reference refuses) | n/a: one confirmed plan is one ledger transaction with its own sequence | CONN-EMERALD-EXCHANGE-XRPL-R001 (nothing is signed on a refusal) | CONN-EMERALD-EXCHANGE-XRPL-R001 (a retry previews again and asks again) | n/a: the ledger client carries its own timeout | CONN-EMERALD-EXCHANGE-XRPL-R001 (the confirmation of CONN-EMERALD-EXCHANGE-XRPL-R015 is required) | n/a: no persisted state in the connector |
| `CONN-EMERALD-EXCHANGE-XRPL-R002` | CONN-EMERALD-EXCHANGE-XRPL-R002 (an amount that is not positive is refused) | CONN-EMERALD-EXCHANGE-XRPL-R002 (an unset issuer refuses) | n/a: one confirmed plan is one ledger transaction with its own sequence | CONN-EMERALD-EXCHANGE-XRPL-R002 (the ledger result code is reported) | CONN-EMERALD-EXCHANGE-XRPL-R002 (a retry previews again and asks again) | n/a: the ledger client carries its own timeout | CONN-EMERALD-EXCHANGE-XRPL-R002 (the confirmation of CONN-EMERALD-EXCHANGE-XRPL-R015 is required) | n/a: no persisted state in the connector |
| `CONN-EMERALD-EXCHANGE-XRPL-R003` | CONN-EMERALD-EXCHANGE-XRPL-R003 (a limit that is not higher is refused on raise) | CONN-EMERALD-EXCHANGE-XRPL-R003 (a missing line refuses) | n/a: one confirmed plan is one ledger transaction with its own sequence | CONN-EMERALD-EXCHANGE-XRPL-R003 (a non-zero balance refuses removal) | CONN-EMERALD-EXCHANGE-XRPL-R003 (a retry previews again and asks again) | n/a: the ledger client carries its own timeout | CONN-EMERALD-EXCHANGE-XRPL-R003 (the confirmation of CONN-EMERALD-EXCHANGE-XRPL-R015 is required) | n/a: no persisted state in the connector |
| `CONN-EMERALD-EXCHANGE-XRPL-R004` | CONN-EMERALD-EXCHANGE-XRPL-R004 (a non-XRP escrow is refused) | CONN-EMERALD-EXCHANGE-XRPL-R004 (a missing escrow refuses) | n/a: one confirmed plan is one ledger transaction with its own sequence | CONN-EMERALD-EXCHANGE-XRPL-R004 (an early cancel reports when it is available) | CONN-EMERALD-EXCHANGE-XRPL-R004 (a retry previews again and asks again) | n/a: the ledger client carries its own timeout | CONN-EMERALD-EXCHANGE-XRPL-R004 (the confirmation of CONN-EMERALD-EXCHANGE-XRPL-R015 is required) | n/a: no persisted state in the connector |
| `CONN-EMERALD-EXCHANGE-XRPL-R005` | CONN-EMERALD-EXCHANGE-XRPL-R005 (a swap without a path is refused) | CONN-EMERALD-EXCHANGE-XRPL-R005 (a missing offer refuses) | n/a: one confirmed plan is one ledger transaction with its own sequence | CONN-EMERALD-EXCHANGE-XRPL-R005 (the ledger result code is reported) | CONN-EMERALD-EXCHANGE-XRPL-R005 (a retry previews again and asks again) | n/a: the ledger client carries its own timeout | CONN-EMERALD-EXCHANGE-XRPL-R005 (the confirmation of CONN-EMERALD-EXCHANGE-XRPL-R015 is required) | n/a: no persisted state in the connector |
