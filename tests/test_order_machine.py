"""The order lifecycle is one explicit machine (EMERALD-OPS-R028, R028.1)."""

from __future__ import annotations

import itertools
import json

import pytest

from emerald_exchange import backends
from emerald_exchange.backends import (
    ALPACA_STATUS,
    CCXT_STATUS,
    POLYMARKET_STATUS,
    OrderSide,
    PaperBackend,
)
from emerald_exchange.order_machine import (
    EDGES,
    TERMINALS,
    ExecutionResult,
    OrderEvent,
    OrderStatus,
    OrderStatusUnknown,
    OrderTransitionRefused,
    TradingMode,
    approved_live_order,
    reported,
    transition,
    venue_status,
)

pytestmark = pytest.mark.spec("EMERALD-OPS-R028")

S, E = OrderStatus, OrderEvent
FIELDS = {"order_id": "o1", "average_price": 1.0, "fees": 0.0, "exchange": "x"}


def _order(
    state: OrderStatus, mode: TradingMode = TradingMode.PAPER
) -> ExecutionResult:
    """An order observed in ``state`` (PARTIAL holds 1.0 filled)."""
    qty = 1.0 if state in (S.PARTIAL, S.FILLED) else 0.0
    return reported(state, observed=True, filled_qty=qty, mode=mode, **FIELDS)


@pytest.mark.parametrize(("edge", "target"), list(EDGES.items()), ids=lambda v: str(v))
def test_every_legal_edge_is_taken(edge, target) -> None:
    state, event = edge
    order = _order(state)
    quantity = 2.0 if event in (E.PARTIAL_FILL, E.FILL) else None
    assert transition(order, event, filled_qty=quantity) is target
    assert order.status is target


def test_every_other_pair_is_refused_with_order_transition_refused() -> None:
    for state, event in itertools.product(S, E):
        if (state, event) in EDGES:
            continue
        order = _order(state)
        with pytest.raises(OrderTransitionRefused) as refused:
            transition(order, event, filled_qty=5.0)
        assert refused.value.code == "ORDER_TRANSITION_REFUSED"
        assert refused.value.detail == {"state": str(state), "event": str(event)}
        assert order.status is state


def test_a_terminal_state_has_no_outgoing_edge() -> None:
    assert TERMINALS == {S.FILLED, S.CANCELLED, S.REJECTED}
    assert not [edge for edge in EDGES if edge[0] in TERMINALS]


def test_a_filled_order_cannot_be_cancelled_on_the_paper_backend() -> None:
    backend = PaperBackend()
    done = backend.submit_order("AAPL", OrderSide.BUY, 1.0)
    assert done.status is S.FILLED
    with pytest.raises(OrderTransitionRefused):
        backend.cancel_order(done.order_id)
    assert backend.get_order_status(done.order_id).status is S.FILLED


@pytest.mark.spec("EMERALD-OPS-R028.1")
def test_the_status_and_the_mode_are_set_once() -> None:
    order = _order(S.SUBMITTED)
    with pytest.raises(AttributeError):
        order.status = S.FILLED  # type: ignore[misc]
    with pytest.raises(AttributeError):
        order.mode = TradingMode.LIVE  # type: ignore[misc]
    assert order.status is S.SUBMITTED and order.mode is TradingMode.PAPER


def test_a_partial_fill_only_raises_the_filled_quantity() -> None:
    order = _order(S.SUBMITTED)
    transition(order, E.PARTIAL_FILL, filled_qty=1.0)
    for bad in (1.0, 0.5, None):
        with pytest.raises(OrderTransitionRefused):
            transition(order, E.PARTIAL_FILL, filled_qty=bad)
    transition(order, E.PARTIAL_FILL, filled_qty=2.0)
    with pytest.raises(OrderTransitionRefused):
        transition(order, E.FILL, filled_qty=1.0)
    assert transition(order, E.FILL, filled_qty=3.0) is S.FILLED
    assert order.filled_qty == 3.0


@pytest.mark.spec("EMERALD-OPS-R028.1")
def test_only_a_paper_order_fills_without_being_submitted() -> None:
    paper = _order(S.PENDING, TradingMode.PAPER)
    assert transition(paper, E.FILL, filled_qty=1.0) is S.FILLED
    live = _order(S.PENDING, TradingMode.LIVE)
    with pytest.raises(OrderTransitionRefused):
        transition(live, E.FILL, filled_qty=1.0)


@pytest.mark.spec("EMERALD-OPS-R028.1")
def test_a_live_order_is_submitted_only_inside_a_human_approval() -> None:
    live = ExecutionResult(mode=TradingMode.LIVE, **{**FIELDS, "filled_qty": 0.0})
    with pytest.raises(OrderTransitionRefused):
        transition(live, E.SUBMIT)
    with approved_live_order("a" * 64):
        assert transition(live, E.SUBMIT) is S.SUBMITTED
    paper = ExecutionResult(mode=TradingMode.PAPER, **{**FIELDS, "filled_qty": 0.0})
    assert transition(paper, E.SUBMIT) is S.SUBMITTED


def test_an_unknown_venue_status_is_refused_not_pending() -> None:
    for venue, table in (
        ("alpaca", ALPACA_STATUS),
        ("ccxt", CCXT_STATUS),
        ("polymarket", POLYMARKET_STATUS),
    ):
        with pytest.raises(OrderStatusUnknown) as refused:
            venue_status(venue, table, "frobnicated")
        assert refused.value.code == "ORDER_STATUS_UNKNOWN"
        assert refused.value.detail == {"venue": venue, "reported": "frobnicated"}
        assert set(table.values()) <= set(S) - {S.PENDING}
    assert venue_status("alpaca", ALPACA_STATUS, "Filled") is S.FILLED
    with pytest.raises(OrderStatusUnknown):
        venue_status("alpaca", ALPACA_STATUS, None)


class _Alpaca:
    def __init__(self, status: str) -> None:
        self.status = status

    def get_order_by_id(self, order_id: str):
        from types import SimpleNamespace

        return SimpleNamespace(
            id=order_id, status=self.status, filled_qty="0", filled_avg_price="0"
        )


def test_an_adapter_does_not_turn_an_unknown_venue_status_into_pending() -> None:
    adapter = backends.AlpacaBackend.__new__(backends.AlpacaBackend)
    adapter._mode = TradingMode.LIVE
    adapter._client = _Alpaca("frobnicated")
    with pytest.raises(OrderStatusUnknown):
        adapter.get_order_status("o9")
    adapter._client = _Alpaca("new")
    assert adapter.get_order_status("o9").status is S.SUBMITTED


def test_the_order_tools_answer_a_refusal_with_its_typed_code() -> None:
    from emerald_exchange.mcp.mcp_orders import register_order_tools
    from emerald_exchange.risk_guards import RiskGuard

    class _Collector:
        def __init__(self) -> None:
            self.tools: dict = {}

        def tool(self, **_):
            def keep(fn):
                self.tools[fn.__name__] = fn
                return fn

            return keep

    paper = PaperBackend()
    server = _Collector()
    register_order_tools(server, paper, RiskGuard(), paper)
    done = json.loads(
        server.tools["emerald_orders_submit"](
            mode="paper",
            symbol="AAPL",
            side="buy",
            qty=1.0,
            order_type="market",
            limit_price=0.0,
            confirmation=None,
        )
    )
    answer = json.loads(
        server.tools["emerald_orders"](
            action="cancel",
            symbol="",
            side="buy",
            qty=0.0,
            order_type="market",
            limit_price=0.0,
            order_id=done["order_id"],
            approval_token="",
        )
    )
    assert answer["error"] == "ORDER_TRANSITION_REFUSED"
