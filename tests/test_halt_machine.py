"""The kill switch is one explicit machine with a persisted state (EMERALD-OPS-R030)."""

from __future__ import annotations

import pytest

from emerald_exchange.risk_guards import (
    GuardRefusal,
    GuardStateStore,
    HaltEvent,
    HaltState,
    RiskGuard,
    RiskLimits,
    transition_halt,
)

pytestmark = pytest.mark.spec("EMERALD-OPS-R030")

TOKEN = "s3cret-token"


@pytest.fixture(autouse=True)
def _token(monkeypatch):
    monkeypatch.setenv("EMERALD_STAGE_APPROVAL_TOKEN", TOKEN)


def _check(guard: RiskGuard):
    return guard.pre_trade_check("AAPL", 1, 10.0, 1000.0, 1000.0)


def test_halt_then_resume_with_approval() -> None:
    guard = RiskGuard()
    assert not guard.is_halted
    guard.halt("manual stop")
    assert guard.is_halted
    guard.resume(TOKEN)
    assert not guard.is_halted and _check(guard).approved


def test_halt_is_idempotent_and_keeps_its_first_source() -> None:
    guard = RiskGuard()
    transition_halt(guard, HaltEvent.HALT, reason="a", source="drawdown")
    assert (
        transition_halt(guard, HaltEvent.HALT, reason="b", source="manual")
        is HaltState.HALTED
    )
    assert guard._halt["source"] == "drawdown" and guard._halt["reason"] == "a"


def test_resume_without_approval_is_refused() -> None:
    guard = RiskGuard()
    guard.halt()
    for approval in (None, "", "guess"):
        with pytest.raises(GuardRefusal) as refused:
            guard.resume(approval)
        assert refused.value.code == "RESUME_APPROVAL_REQUIRED"
        assert guard.is_halted


def test_resume_while_active_is_illegal() -> None:
    with pytest.raises(GuardRefusal) as refused:
        RiskGuard().resume(TOKEN)
    assert refused.value.code == "HALT_TRANSITION_ILLEGAL"


def test_a_halted_guard_refuses_every_order() -> None:
    guard = RiskGuard()
    guard.halt()
    for live in (False, True):
        answer = guard.pre_trade_check("AAPL", 1, 10.0, 1000.0, 1000.0, is_live=live)
        assert not answer.approved and answer.code == "TRADING_HALTED"


def test_resume_is_refused_while_the_breaker_that_halted_still_reads_breached() -> None:
    guard = RiskGuard(RiskLimits(max_portfolio_drawdown_pct=0.10))
    guard.check_drawdown(1000.0)
    assert not guard.check_drawdown(800.0).approved and guard.is_halted
    with pytest.raises(GuardRefusal) as refused:
        guard.resume(TOKEN)
    assert refused.value.code == "RESUME_BREAKER_STILL_BREACHED"
    assert refused.value.detail == {"source": "drawdown"}
    guard._peak_equity = 800.0  # a new peak: the reading clears
    assert guard.check_drawdown(800.0).approved
    guard.resume(TOKEN)
    assert not guard.is_halted


def test_a_daily_loss_halt_waits_for_a_clear_reading() -> None:
    guard = RiskGuard(RiskLimits(max_daily_loss_pct=0.03))
    assert not guard.check_daily_loss(-100.0, 1000.0).approved
    with pytest.raises(GuardRefusal) as refused:
        guard.resume(TOKEN)
    assert refused.value.code == "RESUME_BREAKER_STILL_BREACHED"
    guard.check_daily_loss(0.0, 1000.0)
    guard.resume(TOKEN)
    assert not guard.is_halted


def test_halt_survives_restart(tmp_path) -> None:
    path = tmp_path / "state.json"
    first = RiskGuard(store=GuardStateStore(path))
    first.halt("stop", source="drawdown")
    second = RiskGuard(store=GuardStateStore(path))
    assert second.is_halted and second._halt["source"] == "drawdown"
    assert not _check(second).approved
    with pytest.raises(GuardRefusal) as refused:
        second.resume(TOKEN)  # no reading has cleared the breaker since the restart
    assert refused.value.code == "RESUME_BREAKER_STILL_BREACHED"


def test_a_manual_halt_resumes_after_a_restart_with_approval(tmp_path) -> None:
    path = tmp_path / "state.json"
    RiskGuard(store=GuardStateStore(path)).halt("stop")
    second = RiskGuard(store=GuardStateStore(path))
    second.resume(TOKEN)
    assert not RiskGuard(store=GuardStateStore(path)).is_halted


def test_an_unreadable_state_record_leaves_trading_active(tmp_path) -> None:
    path = tmp_path / "state.json"
    path.write_text("{ not json")
    assert not RiskGuard(store=GuardStateStore(path)).is_halted
