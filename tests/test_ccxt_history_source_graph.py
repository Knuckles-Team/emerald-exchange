"""Real connector pack pages and replays Alpaca stock bars into EG."""

import asyncio
import hashlib
import sys

import pytest
from medulla.connector_pack import ConnectorPackClient
from medulla.generated.connector_pack import PackProducer
from scion_sdk.adapters.mcp_tool import McpToolSourceAdapter
from scion_sdk.artifacts.pack import build_content_pack
from scion_sdk.artifacts.resources import ResourceArtifactKind
from scion_sdk.artifacts.tools import ToolArtifactKind
from scion_sdk.ingest.live_declaration import load_declaration as declaration
from scion_sdk.manifest.presets import ToolPreset
from scion_sdk.ports.session import TransportEndpoint
from scion_sdk.runner.syncing import SyncTarget, sync_stream
from scion_sdk.sinks.medulla import MedullaSink
from scion_sdk.transports.mcp import McpTransport

from emerald_exchange import backends
from emerald_exchange.backends import CCXTBackend
from tests.live_engine import PRINCIPAL, TENANT, served_mcp
from tests.live_engine import live_compute as _live_compute
from tests.test_ccxt_history_source import END, START, Exchange
from tests.test_finance_served_graph import (
    CONNECTOR,
    _catalog,
    _mutation_context,
    scoped_client,
)


async def _exercise(server):
    client = await scoped_client(["*"])
    try:
        context = _mutation_context().model_copy(update={"tenant_id": TENANT})
        key = "stock-bars-test:bind"
        await client._send(
            "ConnectorPack",
            {
                "op": {
                    "op": "bind",
                    "request": {
                        "context": context.model_copy(
                            update={"idempotency_key": key}
                        ).model_dump(mode="json"),
                        "connector": CONNECTOR,
                        "importer": "principal:sha256:"
                        + hashlib.sha256(PRINCIPAL.encode()).hexdigest(),
                    },
                }
            },
            None,
            idempotency_key=key,
        )
        async with McpTransport().session(
            TransportEndpoint(in_process=server)
        ) as session:
            pack = await build_content_pack(
                session,
                connector=CONNECTOR,
                kinds=[ToolArtifactKind(), ResourceArtifactKind()],
            )
            imported = await ConnectorPackClient(client).import_pack(
                pack.archive,
                connector=CONNECTOR,
                server_package_version=pack.server_package_version,
                producer=PackProducer(name="stock-bars-test", version="1"),
                catalog=_catalog(),
                context=context,
            )
            assert imported.result == "imported"

            async def authority(_):
                return _catalog(), context

            source = next(
                s
                for s in declaration("emerald_exchange").sources
                if s.source_id == "ccxt-exchange-history"
            )
            raw = {
                **source.preset,
                "server": CONNECTOR,
                "tool": source.tools[0],
                "id_field": source.id_field,
                "text_field": source.text_field,
                "title_field": source.title_field,
                "records_path": source.records_path,
                "params": {
                    **source.preset["params"],
                    "symbol": "BTC/USDT",
                    "start": START,
                    "end": END,
                    "interval": "1m",
                    "license_tag": "licensed",
                },
            }
            adapter = McpToolSourceAdapter(
                ToolPreset.from_mapping(source.source_id, raw),
                connector=CONNECTOR,
                mapping_reference=f"connector:{CONNECTOR}#mappings/ExchangeCandle",
            )
            target = SyncTarget(CONNECTOR, MedullaSink(client, authority), max_pages=3)
            first = await sync_stream(session, adapter, target)
            repeated = await sync_stream(session, adapter, target)
            assert (first.pages, first.records, repeated.pages, repeated.records) == (
                3,
                2,
                3,
                2,
            )
        rows = await client.query.cypher_read(
            "MATCH (n) WHERE n.source_stream IS NOT NULL RETURN n LIMIT 100"
        )
        candles = [
            r["n"]
            for r in rows
            if r["n"].get("source_stream") == "ccxt-exchange-history"
        ]
        assert len(candles) == 2
        assert all(
            c["symbol"] == "BTC/USDT" and c["exchange"] == "binance" for c in candles
        )
        assert (
            len(
                {
                    c["https://knuckles-team.github.io/ontology/core#sourceRecordId"]
                    for c in candles
                }
            )
            == 2
        )
    finally:
        await client.close()


@pytest.fixture(scope="session")
def ccxt_live_compute(tmp_path_factory):
    """This module's own engine, separate from every other module's."""
    yield from _live_compute.__wrapped__(tmp_path_factory)


def test_served_ccxt_history_reimport_into_graph(ccxt_live_compute, monkeypatch):
    backend = CCXTBackend(exchange_id="binance")
    backend._exchange = Exchange()
    backend.connect = lambda: True
    monkeypatch.setattr(backends, "create_backend", lambda *_: backend)
    monkeypatch.setattr(sys, "argv", ["emerald-exchange", "--transport", "stdio"])
    asyncio.run(_exercise(served_mcp()))
