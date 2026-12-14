"""CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006: sources of one record type keep their own field map."""

import pytest
from scion_sdk.ingest.live_declaration import load_declaration

from tests.link_support import served_declaration

PACKAGE = "emerald_exchange"

SHARED = {
    "MultiAssetRecord": (
        "multi-asset-fx",
        "multi-asset-commodity",
        "multi-asset-commodity_spot",
        "multi-asset-real_estate",
    ),
    "CompanyRecord": (
        "fmp-company-profile",
        "fmp-company-income",
        "fmp-company-earnings",
        "fmp-company-logo",
    ),
}


def _fields(declaration, source_id: str) -> set[str]:
    source = declaration.source(source_id)
    assert source is not None, source_id
    mapping = declaration.mapping_for(source)
    assert mapping is not None, f"{source_id} binds no field map"
    return set(mapping.fields)


# spec: CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006
@pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006")
@pytest.mark.parametrize("record_type", sorted(SHARED))
def test_each_source_of_a_shared_record_type_binds_its_own_field_map(
    record_type: str,
) -> None:
    declaration = load_declaration(PACKAGE)
    maps = {source: _fields(declaration, source) for source in SHARED[record_type]}
    assert len({frozenset(fields) for fields in maps.values()}) == len(maps)
    shared = declaration.schema_mappings[record_type]
    assert all(set(shared.fields) >= fields for fields in maps.values())
    assert set(declaration.source_mappings) >= set(maps)


# spec: CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006
@pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006")
def test_a_source_map_names_only_the_keys_its_records_carry() -> None:
    declaration = load_declaration(PACKAGE)
    assert "rate" in _fields(declaration, "multi-asset-fx")
    assert "rate" not in _fields(declaration, "multi-asset-real_estate")
    assert "estimated_value" in _fields(declaration, "multi-asset-real_estate")
    assert "revenue" in _fields(declaration, "fmp-company-income")
    assert "revenue" not in _fields(declaration, "fmp-company-profile")
    assert "image_sha256" in _fields(declaration, "fmp-company-logo")


# spec: CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006
@pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006")
def test_the_activity_sources_keep_their_own_maps_beside_the_record_type_map() -> None:
    declaration = load_declaration(PACKAGE)
    valuation = _fields(declaration, "alpaca-account-valuations")
    benchmark = _fields(declaration, "alpaca-benchmark-levels")
    assert "fields.activityMarketValue" in valuation - benchmark
    assert "fields.activityPrice" in benchmark - valuation
    csv = declaration.mapping_for(declaration.source("alpaca-csv-activities"))
    assert csv is not None and "quantity" in csv.fields


# spec: CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006
@pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R006")
def test_the_served_resources_keep_each_source_map() -> None:
    served = served_declaration(PACKAGE)
    local = load_declaration(PACKAGE)
    assert served.source_mappings == local.source_mappings
    for sources in SHARED.values():
        assert all(source in served.source_mappings for source in sources)
