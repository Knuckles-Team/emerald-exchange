"""XRP and RLUSD payments: fee, destination and ledger result, through governed apply."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_xrpl import register_xrpl_tools
from tests.test_quant_bindings import _register
from tests.xrpl_support import (
    DESTINATION,
    ISSUER,
    RLUSD,
    Ledger,
    apply_env,
    confirm,
    make_session,
)

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R002"),
    pytest.mark.usefixtures("person_confirms"),
]


def _tools(session):
    return _register(register_xrpl_tools, None, session)


def test_xrp_and_rusd_payments(monkeypatch, tmp_path):
    apply_env(monkeypatch, tmp_path)
    monkeypatch.setenv("XRPL_RLUSD_ISSUER_TESTNET", ISSUER)
    lines = {
        "lines": [
            {"account": ISSUER, "currency": RLUSD, "limit": "100", "balance": "0"}
        ]
    }
    session, node, seeds = make_session(Ledger(account_lines=lines))
    tools = _tools(session)
    address = seeds.wallet.classic_address

    preview = json.loads(
        tools["send_xrp"](
            destination=DESTINATION, amount="2.5", wallet_ref="known", request_id="r1"
        )
    )
    assert preview["executed"] is False
    assert preview["fee_drops"] == "10" and preview["destination"] == DESTINATION
    assert preview["transaction"]["Amount"] == "2500000"
    assert preview["transaction"]["SourceTag"] == 7777
    assert "submit" not in node.methods()  # a preview submits nothing

    # Execute without a confirmation is refused and submits nothing.
    nope = json.loads(
        tools["send_xrp"](
            destination=DESTINATION,
            amount="2.5",
            wallet_ref="known",
            request_id="r1",
            execute=True,
        )
    )
    assert nope == {"error": "SIGN_NOT_CONFIRMED"} and "submit" not in node.methods()

    done = json.loads(
        tools["send_xrp"](
            destination=DESTINATION,
            amount="2.5",
            wallet_ref="known",
            request_id="r1",
            execute=True,
            confirmation=confirm(preview),
        )
    )
    assert done["executed"] is True and done["ledger_result"] == "tesSUCCESS"
    assert done["hash"] and done["fee_drops"] == "10"
    submitted = [p for m, p in node.requests if m == "submit"]
    assert len(submitted) == 1 and "tx_blob" in submitted[0]

    rl_preview = json.loads(
        tools["send_rlusd"](
            destination=DESTINATION, amount="3", wallet_ref="known", request_id="r2"
        )
    )
    assert rl_preview["transaction"]["Amount"] == {
        "currency": RLUSD,
        "issuer": ISSUER,
        "value": "3",
    }
    rl_done = json.loads(
        tools["send_rlusd"](
            destination=DESTINATION,
            amount="3",
            wallet_ref="known",
            request_id="r2",
            execute=True,
            confirmation=confirm(rl_preview),
        )
    )
    assert rl_done["ledger_result"] == "tesSUCCESS"
    assert address not in json.dumps(seeds.puts)


def test_each_refusal(monkeypatch, tmp_path):
    apply_env(monkeypatch, tmp_path)
    monkeypatch.delenv("XRPL_RLUSD_ISSUER_TESTNET", raising=False)
    session, node, _ = make_session(Ledger(account_lines={"lines": []}))
    tools = _tools(session)
    args = {"destination": DESTINATION, "wallet_ref": "known", "request_id": "r"}

    assert json.loads(tools["send_rlusd"](amount="1", **args)) == {
        "error": "XRPL_ISSUER_UNSET"
    }
    monkeypatch.setenv("XRPL_RLUSD_ISSUER_TESTNET", ISSUER)
    assert json.loads(tools["send_rlusd"](amount="1", **args)) == {
        "error": "TRUSTLINE_MISSING"
    }
    over = json.loads(tools["send_xrp"](amount="11", **args))
    assert over == {"error": "SPEND_LIMIT_EXCEEDED"}
    assert (
        json.loads(tools["send_xrp"](amount="0.0000001", **args))["error"]
        == "AMOUNT_INVALID"
    )

    session.risk_guard.halt("stop")
    halted = json.loads(tools["send_xrp"](amount="1", **args))
    assert halted["error"] == "KILL_SWITCH_ACTIVE"
    assert "submit" not in node.methods()
