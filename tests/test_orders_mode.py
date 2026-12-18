"""An order names its mode: paper never reaches a live venue and live needs a human approval."""

from __future__ import annotations

import json
from typing import Any

import pytest

from emerald_exchange.backends import PaperBackend, TradingMode
from emerald_exchange.mcp.mcp_orders import order_digest, register_order_tools
from emerald_exchange.risk_guards import RiskGuard, RiskLimits

pytestmark = pytest.mark.spec("EMERALD-OPS-R026")


class _Collector:
    """The registrar's server: keeps the function each ``tool`` decorator wraps."""

    def __init__(self) -> None:
        self.tools: dict[str, Any] = {}

    def tool(self, **_: Any):
        def keep(fn):
            self.tools[fn.__name__] = fn
            return fn

        return keep


class _LiveVenue(PaperBackend):
    """A live-mode venue whose fills are the paper engine's, recording what reached it."""

    def __init__(self) -> None:
        super().__init__()
        self.submitted: list[str] = []

    @property
    def mode(self) -> TradingMode:
        return TradingMode.LIVE

    def submit_order(self, symbol, side, qty, order_type, limit_price=None):
        self.submitted.append(symbol)
        return super().submit_order(symbol, side, qty, order_type, limit_price)


def _submit(live, paper, guard=None, **arguments):
    server = _Collector()
    register_order_tools(server, live, guard or RiskGuard(), paper)
    base = {
        "symbol": "AAPL",
        "side": "buy",
        "qty": 1.0,
        "order_type": "market",
        "limit_price": 100.0,
        "mode": "",
        "confirmation": None,
    }
    return json.loads(server.tools["emerald_orders_submit"](**{**base, **arguments}))


def _promoted() -> RiskGuard:
    """A guard whose stage permits live orders; the approval still has to come with the call."""
    return RiskGuard(RiskLimits(stage="bounded_autonomous"))


def _approval(**order) -> dict[str, Any]:
    plan = {
        "symbol": "AAPL",
        "side": "buy",
        "qty": 1.0,
        "order_type": "market",
        "limit_price": 100.0,
    }
    plan.update(order)
    return {
        "confirmed_by": "owner",
        "confirmed_at_ms": 1,
        "plan_digest": order_digest(**plan),
    }


@pytest.mark.parametrize("mode", ["", "demo", "LIVE"])
def test_a_submit_without_a_valid_mode_is_refused_and_reaches_no_venue(mode):
    live, paper = _LiveVenue(), PaperBackend()
    answer = _submit(live, paper, mode=mode)
    assert answer["error"] == "MODE_REQUIRED"
    assert live.submitted == [] and paper._orders == {}


def test_paper_goes_only_to_the_paper_backend_and_the_answer_proves_it():
    live, paper = _LiveVenue(), PaperBackend()
    answer = _submit(live, paper, mode="paper")
    assert answer["mode"] == "paper" and answer["exchange"] == "paper"
    assert live.submitted == [] and answer["order_id"] in paper._orders


def test_live_without_an_approval_is_refused():
    live, paper = _LiveVenue(), PaperBackend()
    answer = _submit(live, paper, _promoted(), mode="live")
    assert answer["error"] == "LIVE_REQUIRES_APPROVAL"
    assert answer["proposal"]["qty"] == 1.0
    assert answer["digest"] == order_digest(**answer["proposal"])
    assert live.submitted == [] and paper._orders == {}


def test_live_with_an_approval_of_another_order_is_refused():
    live, paper = _LiveVenue(), PaperBackend()
    answer = _submit(
        live, paper, _promoted(), mode="live", confirmation=_approval(qty=2.0)
    )
    assert answer["error"] == "APPROVAL_DIGEST_MISMATCH" and live.submitted == []


def _sized_guard() -> RiskGuard:
    """A promoted guard whose position cap sizes an order of 5 down to 1 (100 * 1 = 0.1% of 100000)."""
    return RiskGuard(RiskLimits(stage="bounded_autonomous", max_position_pct=0.001))


def test_the_proposal_shows_the_risk_sized_quantity_and_only_that_is_approved():
    live, paper = _LiveVenue(), PaperBackend()
    proposed = _submit(live, paper, _sized_guard(), mode="live", qty=5.0)
    assert proposed["error"] == "LIVE_REQUIRES_APPROVAL"
    final = proposed["proposal"]["qty"]
    assert 0 < final < 5.0 and live.submitted == []
    # An approval of the requested size, which is not what would be sent, is refused.
    stale = _submit(
        live,
        paper,
        _sized_guard(),
        mode="live",
        qty=5.0,
        confirmation=_approval(qty=5.0),
    )
    assert stale["error"] == "APPROVAL_DIGEST_MISMATCH"
    assert stale["proposal"]["qty"] == final and live.submitted == []
    # The approval of the proposal goes through, at exactly that quantity.
    sent = _submit(
        live,
        paper,
        _sized_guard(),
        mode="live",
        qty=5.0,
        confirmation=_approval(qty=final),
    )
    assert sent["mode"] == "live" and live.submitted == ["AAPL"]


def test_a_change_after_approval_needs_a_new_approval():
    live, paper = _LiveVenue(), PaperBackend()
    approval = _approval()
    for change in (
        {"qty": 2.0},
        {"symbol": "MSFT"},
        {"side": "sell"},
        {"limit_price": 99.0},
    ):
        answer = _submit(
            live, paper, _promoted(), mode="live", confirmation=approval, **change
        )
        assert answer["error"] == "APPROVAL_DIGEST_MISMATCH"
    assert live.submitted == []


def test_live_with_the_approval_of_this_order_reaches_the_live_backend():
    live, paper = _LiveVenue(), PaperBackend()
    answer = _submit(live, paper, _promoted(), mode="live", confirmation=_approval())
    assert answer["mode"] == "live" and live.submitted == ["AAPL"]
    assert paper._orders == {}


def test_live_against_a_paper_configured_backend_is_refused():
    paper = PaperBackend()
    answer = _submit(paper, paper, mode="live", confirmation=_approval())
    assert answer["error"] == "LIVE_NOT_CONFIGURED" and paper._orders == {}


def test_an_approved_live_order_still_meets_the_stage_gate_of_the_risk_guard():
    live, paper = _LiveVenue(), PaperBackend()
    answer = _submit(live, paper, mode="live", confirmation=_approval())
    assert "paper stage does not permit live orders" in answer["error"]
    assert live.submitted == []


def test_the_served_submit_schema_requires_mode_as_an_enum_and_no_other_order_tool_takes_it():
    from tests.test_order_guard import _served

    served = _served()
    submit = served["emerald_orders_submit"].parameters
    assert "mode" in submit["required"]
    assert submit["properties"]["mode"].get("enum") == ["paper", "live"]
    assert "default" not in submit["properties"]["mode"]
    assert submit["properties"]["confirmation"]
    for other in ("cancel", "status", "halt", "resume"):
        assert "mode" not in served[f"emerald_orders_{other}"].parameters["properties"]
