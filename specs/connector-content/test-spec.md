# CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R003` | `tests/test_pack_extends_core.py` | No core term is redeclared and no retired IRI base remains. |
| T-004 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R004` | `tests/test_surface_contracts.py` | The SDK surface and roll-up checks report no gap. |
| T-005 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007` | `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` |
| T-006 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007` | `tests/test_repo_video_source.py::test_the_video_source_stays_inside_the_sentence_ceiling` |
| T-007 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007` | `tests/test_repo_video_source.py::test_the_video_source_names_its_grounding` |
| T-008 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007` | `tests/test_repo_video_source.py::test_the_video_source_holds_no_private_content` |
| T-009 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008` | `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` |
| T-010 | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008` | `tests/test_repo_video_source.py::test_the_readme_links_the_video_by_release_asset_url` |

## Rows awaiting bound tests
- `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002`: planned proof `tests/test_chain_trades_served.py::test_tool_decodes_logs_from_local_rpc`. Expected: With EMERALD_CHAIN_RPC_URL pointing at a local JSON-RPC server, chain_trades returns decoded EvmTrade values for the block range.. Refusal: With the key unset the tool is not registered; an RPC error returns the SCION-SOURCE-INGEST-R005.16 refusal and no trades..

## Row test entries

- `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007`: `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` (with the ceiling, grounding and privacy tests beside it): the committed source validates against its shape, stays inside the sentence ceiling, names the document each sentence echoes, and holds no private content.
- `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008`: `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` (with the release-asset embed test beside it): the recorded scene content digest matches the committed scene sources, and the README links the video by release asset URL.

- `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R005`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006`: `tests/test_source_field_maps.py::test_each_source_of_a_shared_record_type_binds_its_own_field_map` — loads the declaration and asserts each source of a shared record type binds a different field map and the record-type map holds every source key; `tests/test_source_field_maps.py::test_a_source_map_names_only_the_keys_its_records_carry` asserts a map holds only the keys its records carry.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R005` | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R005` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R005` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006` | n/a: the maps are fixed in the declaration | n/a: the load reads one module | n/a: the load is single-threaded | n/a: the declaration loads whole or not at all | n/a: loading is a pure read | n/a: no I/O beyond the module | n/a: the row holds no credential | n/a: the maps are added in the same release as the SDK 0.17 move |
| `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007` | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R007` (an empty sentence or a broken palette color refuses, named by the bound test) | n/a: the bound test reads no external service | n/a: one test process reads the files | n/a: validation refuses before any upload | n/a: the suite reruns identically | n/a: the suite bounds the run | n/a: the test reads the checkout only | n/a: no state persists between releases |
| `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008` | `CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R008` (a stale digest refuses before any upload) | n/a: the README holds a plain release URL | n/a: one release cuts per version | n/a: a missing asset fails the release procedure | n/a: cutting the release is idempotent | n/a: the release procedure bounds the run | n/a: only the owner cuts a release | n/a: a removed release fails the embed check |
