"""Live is closed, the halt is durable and the order limits hold."""

from __future__ import annotations

import json
from decimal import Decimal

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.backends import (
    AlpacaBackend,
    CCXTBackend,
    FreqtradeBackend,
    OrderSide,
    PaperBackend,
    PolymarketBackend,
    TradingMode,
)
from emerald_exchange.execution_bridge import (
    ExecutionBridge,
    RoutingStatus,
    TradeDecision,
)
from emerald_exchange.mcp.mcp_orders import register_order_tools
from emerald_exchange.mcp.mcp_wallet_operation import WalletOperationSink
from emerald_exchange.payments.rails import LedgerRail, StablecoinRail
from emerald_exchange.risk_guards import RiskGuard, RiskLimits
from tests.test_quant_bindings import _register

ORDERS = "emerald_orders"


class _Venue(PaperBackend):
    """A recorded venue that counts submits and can report live or no quote."""

    def __init__(self, mode=TradingMode.PAPER, last=100.0):
        super().__init__(initial_cash=1_000_000.0)
        self.connect()
        self._reported, self._last, self.submits = mode, last, []

    @property
    def mode(self):
        return self._reported

    def get_quote(self, symbol):
        quote = super().get_quote(symbol)
        quote.last = self._last
        return quote

    def submit_order(self, *args, **kwargs):
        self.submits.append(args)
        return super().submit_order(*args, **kwargs)


def _submit(venue, guard, **arguments):
    tool = _register(register_order_tools, venue, guard)[ORDERS]
    call = {"action": "submit", "symbol": "AAPL", "side": "buy", "qty": 1.0}
    call.update({"order_type": "market", "limit_price": 0.0, "order_id": ""})
    return json.loads(tool(**{**call, **arguments}))


@pytest.mark.spec("EMERALD-OPS-R032")
@pytest.mark.parametrize(
    "backend",
    [
        AlpacaBackend("k", "s", mode=TradingMode.LIVE),
        CCXTBackend(mode=TradingMode.LIVE),
        FreqtradeBackend(mode=TradingMode.LIVE),
        PolymarketBackend(mode=TradingMode.LIVE),
    ],
    ids=lambda backend: type(backend).__name__,
)
def test_every_live_backend_refuses_every_order(backend):
    with pytest.raises(Refusal) as refused:
        backend.submit_order("AAPL", OrderSide.BUY, 1.0)
    assert refused.value.code == "LIVE_CLOSED"


@pytest.mark.spec("EMERALD-OPS-R032")
def test_no_order_path_reaches_a_live_venue():
    venue = _Venue(TradingMode.LIVE)
    open_limits = RiskLimits(
        require_human_approval_live=False, stage="bounded_autonomous"
    )
    guard = RiskGuard(open_limits)
    assert _submit(venue, guard)["error"] == "LIVE_CLOSED"
    decision = TradeDecision(symbol="AAPL", side=OrderSide.BUY, qty=1.0)
    routed = ExecutionBridge(venue, guard).route(decision)
    assert routed.status == RoutingStatus.BLOCKED
    envelope = {
        "intent": {
            "operation_id": "place_order",
            "params": {"symbol": "AAPL", "qty": 1},
        }
    }
    ctx = type("Ctx", (), {"backend": venue})
    applied = WalletOperationSink(guard).run(
        ctx, {"wallet_envelope": envelope}, dry_run=False
    )
    assert applied.proposals == [{"refused": "LIVE_CLOSED"}]
    assert venue.submits == []


@pytest.mark.spec("EMERALD-OPS-R033")
def test_the_halt_survives_a_restart(tmp_path):
    path = tmp_path / "state.json"
    RiskGuard(state_path=path).halt("stop")
    restarted = RiskGuard(state_path=path)
    assert restarted.is_halted
    restarted.resume()
    assert not RiskGuard(state_path=path).is_halted


@pytest.mark.spec("EMERALD-OPS-R033")
@pytest.mark.parametrize(
    "content", ["{", "[]", '{"halted": "no", "orders": []}', '{"halted": false}']
)
def test_an_unreadable_state_counts_as_halted(tmp_path, content):
    path = tmp_path / "state.json"
    path.write_text(content)
    guard = RiskGuard(state_path=path)
    assert guard.is_halted
    with pytest.raises(Refusal) as refused:
        guard.resume()
    assert refused.value.code == "KILL_SWITCH_STATE_UNREADABLE"
    assert path.read_text() == content


@pytest.mark.spec("EMERALD-OPS-R033")
def test_a_halt_that_cannot_be_saved_still_holds(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("")
    guard = RiskGuard(state_path=blocker / "state.json")
    report = guard.stop("stop")
    assert guard.is_halted and report["durable"] is False
    assert report["warning"].startswith("NOT DURABLE")


@pytest.mark.spec("EMERALD-OPS-R033")
def test_a_halt_counts_no_venue_orders_it_does_not_know():
    venue = _Venue()
    halt = _register(register_order_tools, venue, RiskGuard())["emerald_orders_halt"]
    assert json.loads(halt())["open_orders"] == 0
    remote = _register(register_order_tools, object(), RiskGuard())
    assert json.loads(remote["emerald_orders_halt"]())["open_orders"] is None


@pytest.mark.spec("EMERALD-OPS-R034")
@pytest.mark.parametrize("last", [0.0, -1.0, float("nan"), float("inf")])
def test_an_order_without_a_valid_price_is_refused(last):
    venue = _Venue(last=last)
    assert "PRICE_UNAVAILABLE" in _submit(venue, RiskGuard())["error"]
    decision = TradeDecision(symbol="AAPL", side=OrderSide.BUY, qty=1.0)
    routed = ExecutionBridge(venue, RiskGuard()).route(decision)
    assert "PRICE_UNAVAILABLE" in routed.reason
    assert venue.submits == []


@pytest.mark.spec("EMERALD-OPS-R034")
def test_the_daily_notional_cap_holds_across_a_restart(tmp_path):
    path = tmp_path / "state.json"
    limits = RiskLimits(max_daily_notional=250.0)
    venue = _Venue()
    first = RiskGuard(limits, path)
    assert "order_id" in _submit(venue, first)
    assert "order_id" in _submit(venue, first)
    refused = _submit(venue, RiskGuard(limits, path))
    assert "daily notional cap" in refused["error"]
    # A limit price on a market order does not lower the counted value.
    cheap = _submit(venue, RiskGuard(limits, path), limit_price=0.01)
    assert "daily notional cap" in cheap["error"]
    assert len(venue.submits) == 2


@pytest.mark.spec("EMERALD-OPS-R034")
def test_no_equity_refuses_and_a_sized_order_needs_cash():
    guard = RiskGuard()
    assert not guard.pre_trade_check("X", 5, 10.0, 0.0, 100.0).approved
    assert not guard.pre_trade_check("X", 500, 10.0, 10_000.0, 1.0).approved


@pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R017")
def test_an_unreadable_trail_refuses():
    def broken(currency):
        raise OSError("down")

    class _Session:
        def client(self):
            raise ValueError("bad trail")

    ledger = LedgerRail(_Session(), "w")
    ledger._address = lambda: "r"
    for rail in (StablecoinRail(), StablecoinRail(trail=broken), ledger):
        with pytest.raises(Refusal) as refused:
            rail.spent_24h("USD")
        assert refused.value.code == "PAYMENTS_TRAIL_UNREADABLE"
    spent = StablecoinRail(trail=lambda currency: Decimal("7")).spent_24h("USDC")
    assert spent == Decimal("7")


@pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R015")
def test_a_plan_digest_alone_applies_nothing(monkeypatch, tmp_path):
    from emerald_exchange.effects import confirmation
    from emerald_exchange.xrpl import payments
    from tests.xrpl_support import DESTINATION, Ledger, apply_env, confirm, make_session

    apply_env(monkeypatch, tmp_path)
    session, node, _ = make_session(Ledger())
    send = (session, DESTINATION, "1", "known", "r1")
    plan = payments.send_xrp(*send, execute=False)
    with pytest.raises(Refusal) as refused:
        payments.send_xrp(*send, execute=True, confirmation=confirm(plan))
    assert refused.value.code == "SIGN_NOT_CONFIRMED"
    assert "submit" not in node.methods()
    with confirmation():
        done = payments.send_xrp(*send, execute=True, confirmation=confirm(plan))
    assert done["executed"] is True and "submit" in node.methods()


@pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R016")
def test_a_payment_without_a_confirmation_is_refused(monkeypatch):
    from emerald_exchange.mcp.mcp_payments import default_service

    monkeypatch.delenv("PAYMENTS_APPROVE_ABOVE", raising=False)
    monkeypatch.setenv("PAYMENTS_PAPER_BALANCE_USD", "10")
    service = default_service(RiskGuard())
    with pytest.raises(Refusal) as asks:
        service.send("paper", "d", "1", "USD", "r1")
    assert asks.value.code == "APPROVAL_REQUIRED"
    with pytest.raises(Refusal) as closed:
        service.send("paper", "d", "1", "USD", "r2", live=True, approved=True)
    assert closed.value.code == "LIVE_CLOSED"
    assert service.send("paper", "d", "1", "USD", "r3", approved=True)["simulated"]
