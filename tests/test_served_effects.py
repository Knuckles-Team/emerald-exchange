"""Every served tool has a reviewed effect, and a money tool asks first."""

from __future__ import annotations

import asyncio
import json
import sys

import pytest
from fastmcp import Client
from scion_sdk.connector import build_server
from scion_sdk.mcp.call_context import APPROVAL_META_KEY
from scion_sdk.mcp.destructive import is_declared_destructive
from scion_sdk.mcp.tool_surface import registered_tools

from emerald_exchange.connector_contracts import EFFECTS
from emerald_exchange.effects import CONFIRMED, HALTS

pytestmark = pytest.mark.spec("EMERALD-OPS-R031")

#: The reviewed tools that move money, start trading, lift a halt or write a
#: wallet secret. Each asks before it acts.
ASKS = {
    "emerald_orders_submit",
    "emerald_orders_cancel",
    "emerald_orders_resume",
    "emerald_x402_pay",
    "emerald_strategy_promote",
    "emerald_payments_send",
    "emerald_xrpl_wallet_create",
    "emerald_xrpl_sign",
    "emerald_xrpl_send_xrp",
    "emerald_xrpl_send_rlusd",
    "emerald_xrpl_trust_set",
    "emerald_xrpl_trust_raise",
    "emerald_xrpl_trust_remove",
    "emerald_xrpl_escrow_create",
    "emerald_xrpl_escrow_release",
    "emerald_xrpl_escrow_refuse",
    "emerald_xrpl_offer_create",
    "emerald_xrpl_offer_cancel",
    "emerald_xrpl_amm_swap",
    "wallet_operation_apply",
}
STOPS = {"emerald_orders_halt", "emerald_payments_halt", "emerald_xrpl_halt"}
#: Writes that stay in this connector's own state or our graph.
WRITES = STOPS | {
    "emerald_debate_record_round",
    "emerald_ingest_snapshot",
    "emerald_journal_record_geopolitical_risk",
    "emerald_journal_record_sentiment",
    "emerald_journal_record_strategy_card",
    "emerald_risk_daily_loss_check",
    "emerald_risk_drawdown_check",
    "emerald_signals_surveillance",
    "emerald_strategy_backtest",
}
META = {APPROVAL_META_KEY: "approval-test"}


def _server():
    from emerald_exchange.mcp_server import get_mcp_instance

    argv, sys.argv = sys.argv, ["emerald-exchange", "--transport", "stdio"]
    try:
        return get_mcp_instance()[0]
    finally:
        sys.argv = argv


@pytest.fixture(scope="module")
def tools():
    return registered_tools(_server())


def test_every_served_tool_is_on_the_reviewed_list(tools):
    """A new tool fails here until its effect is reviewed and declared."""
    assert set(tools) == set(EFFECTS)


def test_the_effect_table_matches_the_review(tools):
    def named(effect):
        return {name for name, value in EFFECTS.items() if value == effect}

    assert named("destructive") == ASKS
    assert named("write") == WRITES
    assert CONFIRMED == ASKS and HALTS == STOPS
    assert set(EFFECTS.values()) == {"read", "write", "destructive"}


def test_each_tool_is_served_with_its_effect(tools):
    for name, tool in tools.items():
        hints = tool.annotations
        read = EFFECTS.get(name) == "read"
        destructive = name in ASKS
        assert hints.readOnlyHint is read, name
        assert hints.destructiveHint is destructive, name
        if destructive:
            assert is_declared_destructive(tool.fn), name


@pytest.mark.spec("EMERALD-OPS-R035")
def test_the_declared_connector_and_the_start_command_serve_the_same_tools(tools):
    _, mcp = build_server("emerald_exchange", command_args=[])
    declared = registered_tools(mcp)
    assert set(declared) == set(tools)
    for name, tool in declared.items():
        assert tool.annotations == tools[name].annotations, name
        assert is_declared_destructive(tool.fn) is is_declared_destructive(
            tools[name].fn
        ), name


def test_a_halt_takes_nothing_that_could_start_something(tools):
    for name in STOPS:
        properties = set(tools[name].parameters["properties"])
        assert properties == {"reason", "idempotency_key"}, name


def _call(name, arguments, meta=META):
    async def run():
        async with Client(_server()) as client:
            result = await client.call_tool(name, arguments, meta=meta)
            return json.loads(result.content[0].text)

    return asyncio.run(run())


SUBMIT = {"symbol": "AAPL", "qty": 1, "order_type": "limit", "limit_price": 100.0}


@pytest.mark.parametrize(
    "name,arguments",
    [
        ("emerald_orders_submit", SUBMIT),
        ("emerald_orders_cancel", {"order_id": "PAPER-1"}),
        ("emerald_orders_resume", {}),
        (
            "emerald_payments_send",
            {
                "rail": "paper",
                "to": "d",
                "amount": "1",
                "currency": "USD",
                "request_id": "r1",
            },
        ),
    ],
)
def test_an_unconfirmed_money_call_does_nothing(name, arguments):
    assert _call(name, arguments)["error"] == "CONFIRMATION_REQUIRED"


def test_no_setting_answers_the_question(monkeypatch):
    monkeypatch.setenv("SCION_ALLOW_DESTRUCTIVE", "true")
    assert _call("emerald_orders_resume", {})["error"] == "CONFIRMATION_REQUIRED"


def test_a_confirmed_paper_order_runs_and_a_halt_runs_at_once():
    placed = _call("emerald_orders_submit", {**SUBMIT, "confirm": True})
    assert placed["order_id"].startswith("PAPER-"), placed
    for _ in range(2):
        halted = _call("emerald_orders_halt", {}, meta={})
        assert halted["status"] == "HALTED" and halted["durable"] is True
        assert halted["open_orders"] == 0 and "warning" not in halted
    refused = _call("emerald_orders_submit", {**SUBMIT, "confirm": True})
    assert "halted" in refused["error"]
    assert _call("emerald_orders_resume", {"confirm": True}) == {"status": "RESUMED"}


@pytest.mark.spec("EMERALD-OPS-R037")
def test_a_cancel_reaches_the_backend_only_after_a_confirmation(monkeypatch):
    from emerald_exchange.backends import PaperBackend

    cancelled = []

    def cancel_order(self, order_id):
        cancelled.append(order_id)
        return True

    monkeypatch.setattr(PaperBackend, "cancel_order", cancel_order)
    refused = _call("emerald_orders_cancel", {"order_id": "PAPER-1"})
    assert refused["error"] == "CONFIRMATION_REQUIRED" and cancelled == []
    done = _call("emerald_orders_cancel", {"order_id": "PAPER-1", "confirm": True})
    assert done == {"order_id": "PAPER-1", "cancelled": True}
    assert cancelled == ["PAPER-1"]
