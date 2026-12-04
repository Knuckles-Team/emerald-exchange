"""Account and portfolio reads return the ledger result unchanged."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_xrpl import register_xrpl_tools
from tests.test_quant_bindings import _register
from tests.xrpl_support import Ledger, make_session

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R006")

INFO = {"account_data": {"Account": "rA", "Balance": "5000000", "Sequence": 3}}
LINES = {"lines": [{"account": "rI", "currency": "USD", "balance": "4", "limit": "10"}]}
OFFERS = {"offers": [{"seq": 9, "taker_gets": "1", "taker_pays": "2"}]}
OBJECTS = {"account_objects": [{"LedgerEntryType": "Escrow", "Amount": "100"}]}


def test_account_and_portfolio_queries():
    session, node, _ = make_session(
        Ledger(
            account_info=INFO,
            account_lines=LINES,
            account_offers=OFFERS,
            account_objects=OBJECTS,
        )
    )
    tools = _register(register_xrpl_tools, None, session)
    info = json.loads(tools["account_info"](address="rA"))
    assert info["account_data"]["Balance"] == "5000000"
    balances = json.loads(tools["balances"](address="rA"))
    assert (
        balances["account_data"]["Sequence"] == 3
        and balances["lines"] == LINES["lines"]
    )
    assert json.loads(tools["offers"](address="rA"))["offers"] == OFFERS["offers"]
    assert (
        json.loads(tools["escrows"](address="rA"))["account_objects"]
        == OBJECTS["account_objects"]
    )
    assert {
        "account_info",
        "account_lines",
        "account_offers",
        "account_objects",
    } <= set(node.methods())


def test_absent_account_is_refused():
    missing = {"status": "error", "error": "actNotFound"}
    session, _, _ = make_session(Ledger(account_info=lambda p: missing))
    tools = _register(register_xrpl_tools, None, session)
    assert json.loads(tools["account_info"](address="rNone")) == {
        "error": "ACCOUNT_NOT_FOUND",
        "detail": "actNotFound",
    }
