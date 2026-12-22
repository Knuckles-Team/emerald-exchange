"""Pay-and-retry: preview pays nothing; pay retries exactly once."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_x402 import register_x402_tools
from tests.test_quant_bindings import _register
from tests.xrpl_support import (
    ISSUER,
    RLUSD,
    Http,
    Ledger,
    apply_env,
    confirm,
    make_session,
)

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R002"),
    pytest.mark.usefixtures("person_confirms"),
]

LINES = {
    "lines": [{"account": ISSUER, "currency": RLUSD, "limit": "100", "balance": "0"}]
}
ARGS = {
    "resource": "https://api.example/data",
    "max_amount": "5",
    "wallet_ref": "known",
}


def _setup(monkeypatch, tmp_path, http):
    apply_env(monkeypatch, tmp_path)
    monkeypatch.setenv("XRPL_RLUSD_ISSUER_TESTNET", ISSUER)
    session, node, _ = make_session(Ledger(account_lines=LINES))
    tools = _register(register_x402_tools, None, session, http)
    return tools["emerald_x402"], node


def test_pay_and_retry_loop(monkeypatch, tmp_path):
    http = Http()
    tool, node = _setup(monkeypatch, tmp_path, http)

    preview = json.loads(tool(action="preview", **ARGS))
    assert preview["price"]["amount"] == "3.0" and preview["paid"] is False
    assert len(http.calls) == 1 and "submit" not in node.methods()  # pays nothing

    plan = json.loads(tool(action="pay", **ARGS))
    assert plan["paid"] is False and plan["settlement"]["plan_digest"]
    assert "submit" not in node.methods()

    http.calls.clear()
    paid = json.loads(
        tool(
            action="pay", **ARGS, execute=True, confirmation=confirm(plan["settlement"])
        )
    )
    assert paid["paid"] is True and paid["body"] == "paid content" and paid["hash"]
    assert len(http.calls) == 2  # the 402 and exactly one retry
    assert http.calls[1]["headers"]["X-Payment-Challenge-Id"] == "ch-1"
    assert http.calls[1]["headers"]["X-Payment-Transaction"] == paid["hash"]
    assert node.methods().count("submit") == 1


def test_second_402_is_rejected(monkeypatch, tmp_path):
    http = Http(then=(402, ""))
    tool, node = _setup(monkeypatch, tmp_path, http)
    plan = json.loads(tool(action="pay", **ARGS))
    out = json.loads(
        tool(
            action="pay", **ARGS, execute=True, confirmation=confirm(plan["settlement"])
        )
    )
    assert out == {"error": "X402_PAYMENT_REJECTED", "detail": "bad proof"}
    assert len(http.calls) == 3  # the plan's 402, then the 402 and one retry


def test_price_over_the_caller_maximum_pays_nothing(monkeypatch, tmp_path):
    http = Http(amount="9")
    tool, node = _setup(monkeypatch, tmp_path, http)
    out = json.loads(tool(action="pay", **ARGS))
    assert out["error"] == "X402_AMOUNT_EXCEEDS_MAX" and "submit" not in node.methods()
    assert (
        json.loads(tool(action="pay", resource="http://x", max_amount="1"))["error"]
        == "X402_URL_INVALID"
    )
