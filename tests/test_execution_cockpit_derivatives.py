"""Tests for execution-bridge (EE-032), cockpit (EE-033), derivatives (EE-034).

Engine-dependent assertions gate on the ``engine_client`` fixture so the suite
passes cleanly offline (no socket).
"""

import json

from emerald_exchange.analyses import calibrate, implied_vol, smile, vol_arb
from emerald_exchange.backends import (
    OrderSide,
    OrderType,
    PaperBackend,
    TradingMode,
)
from emerald_exchange.cockpit import build_snapshot, cockpit, render_snapshot
from emerald_exchange.execution_bridge import (
    ExecutionBridge,
    RoutingStatus,
    TradeDecision,
)
from emerald_exchange.risk_guards import RiskGuard, RiskLimits


# ── A live-mode paper backend: behaves like paper but reports LIVE mode, so we
# can exercise the live gate without any real venue. ──────────────────────────
class LiveLabeledPaperBackend(PaperBackend):
    @property
    def mode(self) -> TradingMode:
        return TradingMode.LIVE


# ──────────────────────────────────────────────────────────────────────────
# DELIVERABLE 1 — Execution bridge gating proof
# ──────────────────────────────────────────────────────────────────────────


def test_paper_decision_executes(paper_backend, risk_guard):
    bridge = ExecutionBridge(paper_backend, risk_guard)
    decision = TradeDecision(
        symbol="AAPL",
        side=OrderSide.BUY,
        qty=1.0,
        order_type=OrderType.LIMIT,
        limit_price=100.0,
        source="debate",
    )
    result = bridge.route(decision)
    assert result.status == RoutingStatus.EXECUTED
    assert result.is_live is False
    assert result.execution is not None
    assert result.execution.order_id.startswith("PAPER-")


def test_live_decision_blocked_while_paper_executes():
    """THE gating proof: identical decision — live is blocked, paper executes."""
    risk_guard = RiskGuard(
        RiskLimits(stage="bounded_autonomous", require_human_approval_live=True)
    )

    decision = TradeDecision(
        symbol="AAPL",
        side=OrderSide.BUY,
        qty=1.0,
        order_type=OrderType.LIMIT,
        limit_price=100.0,
    )

    # LIVE path — blocked, no order placed.
    live_backend = LiveLabeledPaperBackend(initial_cash=100_000.0)
    live_backend.connect()
    live_bridge = ExecutionBridge(live_backend, risk_guard)
    live_result = live_bridge.route(decision)
    assert live_result.status == RoutingStatus.APPROVAL_REQUIRED
    assert live_result.execution is None
    assert "approval" in live_result.reason.lower()

    # PAPER path — same decision runs freely.
    paper_backend = PaperBackend(initial_cash=100_000.0)
    paper_backend.connect()
    paper_bridge = ExecutionBridge(paper_backend, risk_guard)
    paper_result = paper_bridge.route(decision)
    assert paper_result.status == RoutingStatus.EXECUTED
    assert paper_result.execution is not None


def test_live_needs_an_approval_of_exactly_the_final_order():
    """The proposal carries the risk-sized order's digest; only that digest routes."""
    risk_guard = RiskGuard(RiskLimits(stage="bounded_autonomous"))
    backend = LiveLabeledPaperBackend(initial_cash=100_000.0)
    backend.connect()
    bridge = ExecutionBridge(backend, risk_guard)
    decision = TradeDecision(
        symbol="AAPL",
        side=OrderSide.BUY,
        qty=1.0,
        order_type=OrderType.LIMIT,
        limit_price=100.0,
    )
    proposed = bridge.route(decision)
    assert proposed.status == RoutingStatus.APPROVAL_REQUIRED
    assert proposed.proposal_digest and proposed.adjusted_qty == 1.0
    stale = bridge.route(decision, approval_digest="0" * 64)
    assert stale.status == RoutingStatus.APPROVAL_REQUIRED
    assert "APPROVAL_DIGEST_MISMATCH" in stale.reason and stale.execution is None
    approved = bridge.route(decision, approval_digest=proposed.proposal_digest)
    assert approved.status == RoutingStatus.EXECUTED
    assert approved.approved is True


def test_live_sizing_happens_before_the_proposal_and_a_resized_order_needs_a_new_approval():
    guard = RiskGuard(RiskLimits(stage="bounded_autonomous", max_position_pct=0.001))
    backend = LiveLabeledPaperBackend(initial_cash=100_000.0)
    backend.connect()
    bridge = ExecutionBridge(backend, guard)
    decision = TradeDecision(
        symbol="AAPL",
        side=OrderSide.BUY,
        qty=50.0,
        order_type=OrderType.LIMIT,
        limit_price=100.0,
    )
    proposed = bridge.route(decision)
    assert 0 < proposed.adjusted_qty < 50.0
    # The digest of the requested size is not the order that would be sent.
    from emerald_exchange.order_machine import order_digest

    requested = order_digest(
        "AAPL", str(OrderSide.BUY), 50.0, str(OrderType.LIMIT), 100.0
    )
    refused = bridge.route(decision, approval_digest=requested)
    assert (
        refused.status == RoutingStatus.APPROVAL_REQUIRED and refused.execution is None
    )
    sent = bridge.route(decision, approval_digest=proposed.proposal_digest)
    assert sent.status == RoutingStatus.EXECUTED
    assert sent.adjusted_qty == proposed.adjusted_qty


def test_halted_guard_blocks_even_paper():
    risk_guard = RiskGuard()
    risk_guard.halt("test")
    backend = PaperBackend(initial_cash=100_000.0)
    backend.connect()
    bridge = ExecutionBridge(backend, risk_guard)
    result = bridge.route(
        TradeDecision(symbol="AAPL", side=OrderSide.BUY, qty=1.0, limit_price=100.0)
    )
    assert result.status == RoutingStatus.BLOCKED


def test_invalid_decision_rejected(paper_backend, risk_guard):
    bridge = ExecutionBridge(paper_backend, risk_guard)
    result = bridge.route(TradeDecision(symbol="", side=OrderSide.BUY, qty=0.0))
    assert result.status == RoutingStatus.REJECTED


def test_decision_from_dict():
    d = TradeDecision.from_dict(
        {
            "symbol": "BTC/USD",
            "side": "sell",
            "qty": 2,
            "order_type": "limit",
            "limit_price": 50000,
            "source": "optimizer",
        }
    )
    assert d.symbol == "BTC/USD"
    assert d.side == OrderSide.SELL
    assert d.order_type == OrderType.LIMIT
    assert d.limit_price == 50000.0


def test_result_to_dict_serializable(paper_backend, risk_guard):
    bridge = ExecutionBridge(paper_backend, risk_guard)
    result = bridge.route(
        TradeDecision(symbol="AAPL", side=OrderSide.BUY, qty=1.0, limit_price=100.0)
    )
    payload = json.dumps(result.to_dict())
    assert "execution" in payload


# ──────────────────────────────────────────────────────────────────────────
# DELIVERABLE 2 — Cockpit
# ──────────────────────────────────────────────────────────────────────────


def test_cockpit_snapshot_offline_safe(paper_backend, risk_guard):
    snap = build_snapshot(paper_backend, risk_guard, watchlist=["AAPL", "BTC/USD"])
    # All required fields present.
    assert snap.engine["status"] in ("online", "offline")
    assert snap.account["exchange"] == "paper"
    assert "kill_switch" in snap.risk
    assert "drawdown_pct" in snap.risk
    assert len(snap.quotes) == 2
    # JSON-serializable structured snapshot.
    json.loads(snap.to_json())


def test_cockpit_renders_plain_and_default(paper_backend, risk_guard):
    snap = build_snapshot(paper_backend, risk_guard, watchlist=["AAPL"])
    plain = render_snapshot(snap, use_rich=False)
    assert "EMERALD COCKPIT" in plain
    assert "ACCOUNT" in plain
    assert "RISK" in plain
    # Default cockpit() with no args is offline-safe and returns text.
    out = cockpit(watchlist=["AAPL"], use_rich=False)
    assert "ENGINE" in out


def test_cockpit_engine_offline_when_no_socket(paper_backend, risk_guard, monkeypatch):
    # Force the engine probe to report unreachable.
    import emerald_exchange.cockpit as cm

    monkeypatch.setattr(
        "emerald_exchange._engine.finance_engine", lambda: None, raising=True
    )
    snap = cm.build_snapshot(paper_backend, risk_guard)
    assert snap.engine["status"] == "offline"


def test_cockpit_signals_render(paper_backend, risk_guard):
    snap = build_snapshot(
        paper_backend,
        risk_guard,
        signals=[{"name": "momentum", "value": 0.42}],
    )
    text = render_snapshot(snap, use_rich=False)
    assert "SIGNALS" in text
    assert "momentum" in text


# ──────────────────────────────────────────────────────────────────────────
# DELIVERABLE 3 — Derivatives / SABR
# ──────────────────────────────────────────────────────────────────────────


def test_derivatives_offline_returns_error(monkeypatch):
    from emerald_exchange import _engine

    monkeypatch.setattr(_engine, "_COMPUTE_CACHE", None)
    assert implied_vol(1.0, 1.0, 1.0, 0.2, 0.5, 0.0, 0.3) == {
        "error": _engine.ENGINE_REQUIRED_ERR
    }
    assert "error" in smile(1.0, [0.9, 1.1], 1.0, 0.2, 0.5, 0.0, 0.3)
    assert "error" in calibrate(1.0, 1.0, [0.9, 1.1], [0.2, 0.21])


def test_derivatives_length_mismatch():
    res = calibrate(1.0, 1.0, [0.9, 1.0, 1.1], [0.2, 0.21])
    assert "error" in res


def test_sabr_implied_vol_engine(live_engine):
    res = implied_vol(f=1.0, k=1.0, t=1.0, alpha=0.2, beta=0.5, rho=-0.3, nu=0.4)
    assert res["implied_vol"] > 0


def test_sabr_smile_engine(live_engine):
    res = smile(
        f=1.0,
        strikes=[0.8, 0.9, 1.0, 1.1, 1.2],
        t=1.0,
        alpha=0.2,
        beta=0.5,
        rho=-0.3,
        nu=0.4,
    )
    assert len(res["vols"]) == 5
    assert all(v > 0 for v in res["vols"])


def test_sabr_calibrate_engine_and_vol_arb_refused(live_engine):
    strikes = [0.8, 0.9, 1.0, 1.1, 1.2]
    market_vols = smile(1.0, strikes, 1.0, 0.25, 0.5, -0.2, 0.5)["vols"]
    cal = calibrate(f=1.0, t=1.0, strikes=strikes, market_vols=market_vols, beta=0.5)
    assert {"alpha", "beta", "rho", "nu", "rmse", "converged"} <= set(cal.keys())
    arb = vol_arb(f=1.0, t=1.0, strikes=strikes, market_vols=market_vols, beta=0.5)
    assert arb["error"] == "not_served"
    assert arb["method"].endswith("#VolatilityArbitrageAnalysis")
