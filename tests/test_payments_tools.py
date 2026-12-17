"""One typed tool per payments operation; only send and halt change state."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_payments import default_service, register_payments_tools
from emerald_exchange.risk_guards import RiskGuard
from tests.test_quant_bindings import _register
from tests.xrpl_support import served

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R008")

OPERATIONS = (
    "send",
    "get_balance",
    "get_spend_limits",
    "get_payment",
    "list_payments",
    "list_pending_approvals",
    "halt",
)


def test_one_typed_tool_per_operation(monkeypatch):
    tools, _, _ = served()
    assert {f"emerald_payments_{op}" for op in OPERATIONS} <= tools
    assert not [
        t for t in tools if t.startswith("emerald_payments") and t.endswith("_action")
    ]

    monkeypatch.setenv("PAYMENTS_PAPER_BALANCE_USD", "100")
    monkeypatch.setenv("PAYMENTS_APPROVE_ABOVE", "50")
    guard = RiskGuard()
    registered = _register(register_payments_tools, guard, default_service(guard))
    assert set(registered) == set(OPERATIONS)

    sent = json.loads(
        registered["send"](
            rail="paper", to="d", amount="5", currency="USD", request_id="r1"
        )
    )
    assert sent["simulated"] is True
    assert (
        json.loads(registered["get_payment"](payment_id=sent["payment_id"]))["rail"]
        == "paper"
    )
    assert (
        json.loads(registered["list_payments"]())["payments"][0]["payment_id"]
        == sent["payment_id"]
    )
    assert (
        json.loads(registered["get_balance"](rail="paper", currency="USD"))["balance"]
        == "95"
    )
    limits = json.loads(registered["get_spend_limits"](currency="USD"))
    assert limits["approve_above"] == "50" and limits["mode"] == "paper"

    held = json.loads(
        registered["send"](
            rail="paper", to="d", amount="60", currency="USD", request_id="r2"
        )
    )
    assert held["error"] == "APPROVAL_REQUIRED"
    pending = json.loads(registered["list_pending_approvals"]())["pending"]
    assert pending[0]["plan_digest"] == held["detail"]
    confirmation = {
        "confirmed_by": "owner",
        "confirmed_at_ms": 1,
        "plan_digest": held["detail"],
    }
    ok = json.loads(
        registered["send"](
            rail="paper",
            to="d",
            amount="60",
            currency="USD",
            request_id="r2",
            confirmation=confirmation,
        )
    )
    assert (
        ok["simulated"] is True
        and json.loads(registered["list_pending_approvals"]())["pending"] == []
    )

    assert json.loads(registered["halt"](reason="stop")) == {
        "halted": True,
        "reason": "stop",
    }
    after = json.loads(
        registered["send"](
            rail="paper", to="d", amount="1", currency="USD", request_id="r3"
        )
    )
    assert after["error"] == "KILL_SWITCH_ACTIVE"
    assert json.loads(registered["get_payment"](payment_id="missing")) == {
        "error": "PAYMENT_NOT_FOUND"
    }


def test_list_payments_answers_the_ledger_projection_arbora_reads(monkeypatch):
    monkeypatch.setenv("PAYMENTS_PAPER_BALANCE_USD", "100")
    monkeypatch.setenv("PAYMENTS_APPROVE_ABOVE", "50")
    guard = RiskGuard()
    registered = _register(register_payments_tools, guard, default_service(guard))
    for request_id, amount in (("r1", "5"), ("r2", "7")):
        json.loads(
            registered["send"](
                rail="paper",
                to="d",
                amount=amount,
                currency="USD",
                request_id=request_id,
            )
        )
    answer = json.loads(registered["list_payments"](limit=1))
    assert set(answer) >= {"entries", "next_cursor", "payments"}
    (entry,) = answer["entries"]
    assert set(entry) == {
        "entry_id",
        "direction",
        "amount",
        "currency",
        "status",
        "refusal_code",
        "at_ms",
    }
    assert entry["direction"] == "debit" and entry["status"] == "settled"
    assert entry["refusal_code"] is None and entry["currency"] == "USD"
    assert isinstance(entry["at_ms"], int) and entry["at_ms"] > 0
    both = json.loads(registered["list_payments"]())["entries"]
    assert [e["at_ms"] for e in both] == sorted(
        (e["at_ms"] for e in both), reverse=True
    )
