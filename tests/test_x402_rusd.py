"""RLUSD settlement: ledger result, the replay no-op and the missing trust line."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_x402 import register_x402_tools
from emerald_exchange.xrpl import attribution
from tests.test_quant_bindings import _register
from tests.xrpl_support import (
    DESTINATION,
    ENV,
    ISSUER,
    RLUSD,
    Http,
    Ledger,
    apply_env,
    confirm,
    make_session,
)

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R004"),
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


def _tool(monkeypatch, tmp_path, ledger, http):
    apply_env(monkeypatch, tmp_path)
    monkeypatch.setenv("XRPL_RLUSD_ISSUER_TESTNET", ISSUER)
    session, node, _ = make_session(ledger)
    return _register(register_x402_tools, None, session, http)["emerald_x402"], node


def test_rusd_settlement(monkeypatch, tmp_path):
    tool, node = _tool(monkeypatch, tmp_path, Ledger(account_lines=LINES), Http())
    plan = json.loads(tool(action="pay", **ARGS))
    paid = json.loads(
        tool(
            action="pay", **ARGS, execute=True, confirmation=confirm(plan["settlement"])
        )
    )
    assert paid["paid"] is True
    submitted = [p for m, p in node.requests if m == "submit"]
    assert len(submitted) == 1
    # The challenge id rides in the attribution memo of the settlement payment.
    memo = plan["settlement"]["transaction"]["Memos"][0]["Memo"]
    assert bytes.fromhex(memo["MemoData"]).decode().endswith("|ch-1")
    assert plan["settlement"]["transaction"]["Amount"]["currency"] == RLUSD


def test_replay_is_a_noop_and_missing_trust_line_is_refused(monkeypatch, tmp_path):
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    memo = attribution.attach({}, "ch-1")["Memos"]
    trail = {
        "transactions": [
            {
                "ledger_index": 3,
                "tx_json": {
                    "hash": "OLDHASH",
                    "TransactionType": "Payment",
                    "date": 1,
                    "Memos": memo,
                },
            }
        ]
    }
    http = Http()
    tool, node = _tool(
        monkeypatch, tmp_path, Ledger(account_lines=LINES, account_tx=trail), http
    )
    out = json.loads(tool(action="pay", **ARGS, execute=True))
    assert (
        out["paid"] is True
        and out["hash"] == "OLDHASH"
        and out["already_settled"] is True
    )
    assert "submit" not in node.methods()  # nothing sent twice

    tool, node = _tool(
        monkeypatch, tmp_path, Ledger(account_lines={"lines": []}), Http()
    )
    assert json.loads(tool(action="pay", **ARGS)) == {"error": "X402_TRUSTLINE_MISSING"}
    assert "submit" not in node.methods()
    assert DESTINATION
