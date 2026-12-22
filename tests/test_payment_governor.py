"""One governor: limits, kill switch, breaker, approval and attribution."""

from __future__ import annotations

from decimal import Decimal

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.payments.governor import (
    Limits,
    PaymentGovernor,
    configured_limits,
)
from emerald_exchange.risk_guards import RiskGuard
from emerald_exchange.xrpl import risk

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R010")


def _governor(guard, **kw):
    kw.setdefault("limits", lambda cur: Limits(Decimal(10), Decimal(25)))
    return PaymentGovernor(guard, **kw)


def _code(governor, *args, **kw):
    with pytest.raises(Refusal) as refused:
        governor.admit(*args, **kw)
    return refused.value.code


def test_limits_halt_breaker_and_approval(monkeypatch):
    guard = RiskGuard()
    governor = _governor(
        guard, approve_above=lambda cur: Decimal(8), breaker_failures=lambda: 2
    )
    assert governor.admit("5", "USD", "paper", "r1")["admitted"] is True
    assert _code(governor, "11", "USD", "paper", "r2") == "SPEND_LIMIT_EXCEEDED"
    assert (
        _code(governor, "6", "USD", "paper", "r3", trailing_24h=Decimal(20))
        == "SPEND_LIMIT_EXCEEDED"
    )
    assert _code(governor, "9", "USD", "paper", "r4") == "APPROVAL_REQUIRED"
    assert governor.admit("9", "USD", "paper", "r4", approved=True)["admitted"] is True

    # Live is closed, also with an approval.
    assert (
        _code(governor, "1", "USD", "ledger", "r5", live=True, approved=True)
        == "LIVE_CLOSED"
    )
    assert configured_limits("USD") is None  # no hard-coded limit

    # Attribution is checked through the supplied hook.
    def missing():
        raise Refusal("ATTRIBUTION_MISSING")

    assert (
        _code(_governor(guard, attribution=missing), "1", "USD", "paper", "r6")
        == "ATTRIBUTION_MISSING"
    )

    # Consecutive rail failures open the breaker, which halts everything.
    governor.record_failure("ledger")
    assert governor.breaker_open is False
    governor.record_failure("ledger")
    assert governor.breaker_open is True and guard.is_halted
    assert _code(governor, "1", "USD", "paper", "r7") == "KILL_SWITCH_ACTIVE"
    guard.resume()
    assert _code(governor, "1", "USD", "paper", "r8") == "BREAKER_OPEN"
    governor.reset_breaker()
    assert governor.admit("1", "USD", "paper", "r9")["admitted"] is True

    # An unset threshold asks for every payment.
    unset = _governor(guard, approve_above=lambda cur: None)
    assert _code(unset, "1", "USD", "paper", "r10") == "APPROVAL_REQUIRED"


def test_xrpl_check_spend_is_a_client_of_the_governor(monkeypatch):
    guard = RiskGuard()
    governor = risk.xrpl_governor(guard)
    monkeypatch.setenv("XRPL_SOURCE_TAG", "1")
    monkeypatch.setenv("XRPL_AGENT_ID", "a")
    xrpl_code = None
    with pytest.raises(Refusal) as refused:
        risk.check_spend("999", "XRP", governor=governor)
    xrpl_code = refused.value.code
    assert (
        xrpl_code
        == _code(governor, "999", "XRP", "xrpl", "r")
        == "SPEND_LIMIT_EXCEEDED"
    )
