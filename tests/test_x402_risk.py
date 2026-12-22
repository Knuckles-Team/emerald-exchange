"""x402 payments carry XRPL attribution and refuse over the shared limits."""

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
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R006"),
    pytest.mark.usefixtures("person_confirms"),
]

LINES = {
    "lines": [{"account": ISSUER, "currency": RLUSD, "limit": "100", "balance": "0"}]
}
ARGS = {
    "resource": "https://api.example/data",
    "max_amount": "50",
    "wallet_ref": "known",
}


def _tool(monkeypatch, tmp_path, amount="3"):
    apply_env(monkeypatch, tmp_path)
    monkeypatch.setenv("XRPL_RLUSD_ISSUER_TESTNET", ISSUER)
    session, node, _ = make_session(Ledger(account_lines=LINES))
    return (
        _register(register_x402_tools, None, session, Http(amount=amount))[
            "emerald_x402"
        ],
        node,
        session,
    )


def test_shared_attribution_and_spend_caps(monkeypatch, tmp_path):
    tool, node, _ = _tool(monkeypatch, tmp_path)
    plan = json.loads(tool(action="pay", **ARGS))
    tx = plan["settlement"]["transaction"]
    assert tx["SourceTag"] == 7777 and tx["Memos"][0]["Memo"]["MemoType"]  # attributed
    assert json.loads(
        tool(
            action="pay", **ARGS, execute=True, confirmation=confirm(plan["settlement"])
        )
    )["paid"]

    over, node2, _ = _tool(monkeypatch, tmp_path, amount="11")
    assert json.loads(over(action="pay", **ARGS))["error"] == "SPEND_LIMIT_EXCEEDED"
    assert "submit" not in node2.methods()

    halted, node3, session = _tool(monkeypatch, tmp_path)
    session.risk_guard.halt("stop")
    assert json.loads(halted(action="pay", **ARGS))["error"] == "KILL_SWITCH_ACTIVE"
    assert "submit" not in node3.methods()

    monkeypatch.delenv("XRPL_SOURCE_TAG")
    unattributed, node4, _ = _tool(monkeypatch, tmp_path)
    monkeypatch.delenv("XRPL_SOURCE_TAG")
    assert (
        json.loads(unattributed(action="pay", **ARGS))["error"] == "ATTRIBUTION_MISSING"
    )
    assert "submit" not in node4.methods()
