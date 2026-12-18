"""Nine prediction-market and order read tools for arbora."""

from __future__ import annotations

import pytest

from emerald_exchange.exchange_operations import ExchangeReadOperations
from emerald_exchange.order_machine import OrderStatus, reported
from emerald_exchange.prediction_markets import (
    PredictionMarketReader,
    ProviderUnavailable,
)
from tests.test_order_guard import _served

pytestmark = pytest.mark.spec("EMERALD-OPS-R005")

NINE = (
    "list_markets",
    "search_markets",
    "get_market",
    "list_events",
    "search_events",
    "get_event",
    "list_orders",
    "search_orders",
    "get_order",
)

#: Recorded venue responses keyed by endpoint suffix.
RECORDED = {
    "kalshi.com/trade-api/v2/markets": {
        "markets": [
            {"ticker": "RAIN-1", "title": "Will it rain in NYC", "status": "open"},
            {"ticker": "SNOW-1", "title": "Will it snow", "status": "open"},
        ],
        "cursor": "next-1",
    },
    "kalshi.com/trade-api/v2/markets/RAIN-1": {
        "market": {"ticker": "RAIN-1", "title": "Will it rain in NYC"}
    },
    "kalshi.com/trade-api/v2/events": {
        "events": [{"event_ticker": "WX", "title": "Weather"}],
        "cursor": "",
    },
    "kalshi.com/trade-api/v2/events/WX": {
        "event": {"event_ticker": "WX", "title": "Weather"},
        "markets": [{"ticker": "RAIN-1"}],
    },
    "gamma-api.polymarket.com/markets": [
        {"id": "7", "question": "Will it rain", "slug": "rain"}
    ],
    "gamma-api.polymarket.com/events": [{"id": "e1", "title": "Weather", "slug": "wx"}],
    "gamma-api.polymarket.com/markets/7": {"id": "7", "question": "Will it rain"},
}


class _Fetch:
    def __init__(self) -> None:
        self.urls: list[str] = []

    def __call__(self, url, params):
        self.urls.append(url)
        for suffix, body in sorted(RECORDED.items(), key=lambda kv: -len(kv[0])):
            if url.endswith(suffix):
                return body
        raise ConnectionError("https://venue.example/private failed")


class _Venue:
    name = "paper"
    mode = "paper"

    def __init__(self) -> None:
        self.calls: list[str] = []

    def list_orders(self, status="", limit=100):
        self.calls.append("list_orders")
        return [
            reported(
                OrderStatus.FILLED,
                order_id="PAPER-1",
                filled_qty=1.0,
                average_price=10.0,
                fees=0.0,
                exchange="paper",
                raw={"symbol": "ABC"},
            ),
            reported(
                OrderStatus.CANCELLED,
                order_id="PAPER-2",
                filled_qty=0.0,
                average_price=0.0,
                fees=0.0,
                exchange="paper",
            ),
        ]

    def get_order_status(self, order_id):
        self.calls.append("get_order_status")
        return reported(
            OrderStatus.FILLED,
            order_id=order_id,
            filled_qty=1.0,
            average_price=10.0,
            fees=0.0,
            exchange="paper",
        )


def _operations():
    fetch = _Fetch()
    venue = _Venue()
    return ExchangeReadOperations(venue, PredictionMarketReader(fetch)), fetch, venue


def test_nine_read_tools_return_provider_records():
    ops, fetch, venue = _operations()
    served = _served()
    for name in NINE:
        assert f"emerald_exchange_{name}" in served

    page = ops.list_markets("kalshi", status="open", limit=2)
    assert [r["ticker"] for r in page["records"]] == ["RAIN-1", "SNOW-1"]
    assert page["next_cursor"] == "next-1"
    for key in ("source", "as_of", "session", "currency", "unit", "provenance"):
        assert page[key]
    assert page["currency"] == "USD" and page["source"] == "kalshi"

    found = ops.search_markets("RAIN", venue="kalshi")
    assert [r["ticker"] for r in found["records"]] == ["RAIN-1"]
    assert ops.get_market("RAIN-1", venue="kalshi")["records"][0]["ticker"] == "RAIN-1"
    assert ops.list_events("kalshi")["records"][0]["event_ticker"] == "WX"
    assert ops.search_events("weath", venue="kalshi")["records"]
    assert ops.get_event("WX", venue="kalshi")["records"][0]["markets"] == [
        {"ticker": "RAIN-1"}
    ]
    poly = ops.list_markets("polymarket")
    assert poly["records"][0]["id"] == "7" and poly["currency"] == "USDC"

    orders = ops.list_orders()
    assert [r["order_id"] for r in orders["records"]] == ["PAPER-1", "PAPER-2"]
    assert [r["order_id"] for r in ops.search_orders("abc")["records"]] == ["PAPER-1"]
    assert ops.get_order("PAPER-9")["records"][0]["order_id"] == "PAPER-9"
    # Reads only: no venue write was reachable, and only reads were called.
    assert set(venue.calls) <= {"list_orders", "get_order_status"}
    assert all("order" not in url.rsplit("/", 1)[-1] for url in fetch.urls)


def test_venue_failure_is_refused_not_fabricated():
    ops, _fetch, _venue = _operations()
    ops._markets = PredictionMarketReader(
        lambda url, params: (_ for _ in ()).throw(ConnectionError("secret-host"))
    )
    with pytest.raises(ProviderUnavailable) as caught:
        ops.list_markets("kalshi")
    assert str(caught.value) == "provider_unavailable"
    with pytest.raises(ValueError):
        ops.list_markets("nowhere")


def test_reads_work_without_a_venue_and_each_row_names_its_venue():
    ops, _fetch, _venue = _operations()
    page = ops.list_markets()
    assert {r["venue"] for r in page["records"]} == {"kalshi", "polymarket"}
    assert page["source"] == "all" and page["provenance"]["unavailable"] == []
    found = ops.search_markets("rain")
    assert {r["venue"] for r in found["records"]} == {"kalshi", "polymarket"}
    assert ops.list_events()["records"] and {
        r["venue"] for r in ops.list_events()["records"]
    } == {"kalshi", "polymarket"}
    # An id is read from the venue that holds it, without naming the venue.
    assert ops.get_market("RAIN-1")["records"][0]["venue"] == "kalshi"
    assert ops.get_market("7")["records"][0]["venue"] == "polymarket"
    assert ops.get_event("WX")["records"][0]["venue"] == "kalshi"
    # A named venue still answers only that venue.
    assert {r["venue"] for r in ops.list_markets("polymarket")["records"]} == {
        "polymarket"
    }


def test_one_venue_down_is_named_not_hidden():
    ops, _fetch, _venue = _operations()
    healthy = _Fetch()

    def fetch(url, params):
        if "polymarket" in url:
            raise ConnectionError("secret-host")
        return healthy(url, params)

    ops._markets = PredictionMarketReader(fetch)
    page = ops.list_markets()
    assert page["provenance"]["unavailable"] == ["polymarket"]
    assert {r["venue"] for r in page["records"]} == {"kalshi"}


def test_a_cursor_needs_a_named_venue():
    ops, _fetch, _venue = _operations()
    with pytest.raises(ValueError):
        ops.list_markets(cursor="next-1")
