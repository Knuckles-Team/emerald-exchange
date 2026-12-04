"""Epistemic-graph typed-node ingestion — Wire-First coverage.

Exercises the real ``ingest_entities`` + record mappers + ``ingest_backend_snapshot``
seam against a fake ``scion_sdk.ingest`` transport and a fake exchange
backend (no engine, no exchange required), asserting the committed records/
relationships and the trading-record → typed-node mapping.
CONCEPT:AU-KG.ingest.enterprise-source-extractor.
"""

from __future__ import annotations

import re
from types import SimpleNamespace
from typing import Any

import pytest
from medulla.generated.source_ingestion import SourceIngestionRequest
from scion_sdk.ingest import AcceptedContract, IngestError, KnowledgeIngest

from emerald_exchange.backends import OHLCV, AccountInfo, Position, Quote
from emerald_exchange.kg_ingest import (
    CONTRACT,
    ingest_backend_snapshot,
    ingest_entities,
    map_account,
    map_bars,
    map_positions,
    map_quote,
    map_trade,
)


class _FakeTransport:
    """Records every submitted request; no medulla engine required."""

    def __init__(self) -> None:
        self.requests: list[SourceIngestionRequest] = []

    async def accepted_contract(self, _connector: str) -> AcceptedContract:
        return AcceptedContract(CONTRACT.digest)

    async def source_status(self, connector: str, stream: str) -> Any:
        return SimpleNamespace(
            connector=connector, stream=stream, accepted_checkpoint=None
        )

    async def submit(self, request: SourceIngestionRequest) -> Any:
        self.requests.append(request)
        return SimpleNamespace(
            affected_count=len(request.records),
            relationship_count=len(request.relationships),
        )

    async def store_blob(self, _data: bytes) -> str:
        raise AssertionError("emerald-exchange topology ingestion carries no media")


@pytest.fixture
def ingest() -> tuple[KnowledgeIngest, _FakeTransport]:
    transport = _FakeTransport()
    return KnowledgeIngest(transport, loop=None), transport


class _FakeBackend:
    """Minimal ExchangeBackend stand-in returning fixed records."""

    name = "paper"
    mode = "paper"

    def get_account(self):
        return AccountInfo(
            equity=100000.0,
            cash=50000.0,
            buying_power=200000.0,
            margin_used=0.0,
            currency="USD",
            exchange="paper",
        )

    def get_positions(self):
        return [
            Position(
                symbol="AAPL",
                qty=10,
                avg_entry_price=150.0,
                current_price=160.0,
                unrealized_pnl=100.0,
                side="long",
                exchange="paper",
            )
        ]

    def get_quote(self, symbol):
        return Quote(symbol=symbol, bid=159.9, ask=160.1, last=160.0, volume=1_000_000)

    def get_historical(self, symbol, period="1y", interval="1d"):
        return [
            OHLCV(
                timestamp="2026-07-01T00:00:00Z",
                open=155.0,
                high=161.0,
                low=154.0,
                close=160.0,
                volume=2_000_000,
            )
        ]


# --------------------------------------------------------------------------- #
# core write path
# --------------------------------------------------------------------------- #
@pytest.mark.asyncio
async def test_ingest_entities_writes_nodes_and_edges(ingest):
    service, transport = ingest
    res = await ingest_entities(
        [
            {
                "id": "emerald:instrument:AAPL",
                "node_type": "Instrument",
                "name": "AAPL",
            },
            {"id": "emerald:portfolio:paper", "node_type": "Portfolio"},
        ],
        [
            {
                "source": "emerald:portfolio:paper",
                "target": "emerald:instrument:AAPL",
                "relationship": "holdsPosition",
            }
        ],
        ingest=service,
    )
    assert res == {"nodes": 2, "edges": 1}
    assert len(transport.requests) == 1
    request = transport.requests[0]
    record_ids = {record.record_id for record in request.records}
    assert record_ids == {"emerald:instrument:AAPL", "emerald:portfolio:paper"}
    assert request.relationships[0].relation_reference.endswith(
        "relations/Portfolio/holdsPosition"
    )


@pytest.mark.asyncio
async def test_ingest_rejects_missing_node_type(ingest):
    service, _ = ingest
    with pytest.raises(IngestError):
        await ingest_entities([{"id": "legacy"}], ingest=service)


@pytest.mark.asyncio
async def test_ingest_empty_is_rejected(ingest):
    service, _ = ingest
    with pytest.raises(IngestError, match="at least one entity"):
        await ingest_entities([], ingest=service)


def test_map_account_to_portfolio():
    e, r = map_account(
        {
            "equity": 100000.0,
            "cash": 50000.0,
            "buying_power": 200000.0,
            "margin_used": 0.0,
            "currency": "USD",
            "exchange": "paper",
        }
    )
    assert r == []
    node = e[0]
    assert node["id"] == "emerald:portfolio:paper"
    assert node["node_type"] == "Portfolio"
    assert node["equity"] == 100000.0
    assert node["buyingPower"] == 200000.0


def test_map_positions_links_instrument_and_portfolio():
    e, r = map_positions(
        [
            {
                "symbol": "AAPL",
                "qty": 10,
                "avg_entry_price": 150.0,
                "current_price": 160.0,
                "unrealized_pnl": 100.0,
                "side": "long",
                "exchange": "paper",
            }
        ]
    )
    ids = {n["id"]: n for n in e}
    assert "emerald:position:paper:AAPL" in ids
    assert "emerald:instrument:AAPL" in ids
    assert ids["emerald:position:paper:AAPL"]["node_type"] == "Position"
    assert ids["emerald:instrument:AAPL"]["node_type"] == "Instrument"
    rel_types = {rel["relationship"] for rel in r}
    assert rel_types == {"ofInstrument", "holdsPosition"}


def test_map_quote_and_bars_and_trade():
    qe, qr = map_quote(
        {
            "symbol": "BTC",
            "bid": 1.0,
            "ask": 2.0,
            "last": 1.5,
            "volume": 9,
            "timestamp": "",
        }
    )
    assert any(n["node_type"] == "Quote" for n in qe)
    assert qr[0]["relationship"] == "ofInstrument"

    be, br = map_bars(
        "BTC",
        [
            {
                "timestamp": "2026-07-01T00:00:00Z",
                "open": 1,
                "high": 2,
                "low": 0.5,
                "close": 1.5,
                "volume": 3,
            }
        ],
    )
    bar = next(n for n in be if n["node_type"] == "MarketBar")
    assert bar["id"] == "emerald:bar:BTC:2026-07-01T00:00:00Z"
    assert bar["close"] == 1.5
    assert br[0]["relationship"] == "ofInstrument"

    te, tr = map_trade(
        {
            "order_id": "PAPER-000001",
            "status": "filled",
            "filled_qty": 5,
            "average_price": 100.0,
            "fees": 0.5,
            "exchange": "paper",
            "symbol": "AAPL",
        }
    )
    trade = next(n for n in te if n["node_type"] == "Trade")
    assert trade["id"] == "emerald:trade:PAPER-000001"
    assert trade["filledQty"] == 5
    assert {rel["relationship"] for rel in tr} == {
        "settledInPortfolio",
        "tradesInstrument",
    }


def test_map_trade_without_id_is_empty():
    assert map_trade({"status": "filled"}) == ([], [])


# --------------------------------------------------------------------------- #
# high-level snapshot
# --------------------------------------------------------------------------- #
@pytest.mark.asyncio
async def test_ingest_backend_snapshot_pushes_account_positions_quotes_bars(ingest):
    service, transport = ingest
    res = await ingest_backend_snapshot(
        _FakeBackend(),
        ["AAPL"],
        include_history=True,
        ingest=service,
    )
    assert res is not None and res["nodes"] > 0
    # portfolio + position + instrument + quote + bar all present
    request = transport.requests[0]
    node_types = {
        re.split(r"[/#]", record.mapping_reference)[-1] for record in request.records
    }
    assert {"Portfolio", "Position", "Instrument", "Quote", "MarketBar"} <= node_types
