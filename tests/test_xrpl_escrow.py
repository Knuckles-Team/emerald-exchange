"""Escrow-gated work: create, release, refuse and expire."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_xrpl import register_xrpl_tools
from emerald_exchange.xrpl.escrow import condition_for, fulfillment_for
from tests.test_quant_bindings import _register
from tests.xrpl_support import DESTINATION, Ledger, apply_env, confirm, make_session

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R004"),
    pytest.mark.usefixtures("person_confirms"),
]

PREIMAGE = bytes(range(32))


def _escrow(after: int) -> dict:
    return {
        "account_objects": [
            {
                "LedgerEntryType": "Escrow",
                "Condition": condition_for(PREIMAGE),
                "CancelAfter": after,
            }
        ]
    }


def _tools(ledger: Ledger):
    session, node, _ = make_session(ledger)
    return _register(register_xrpl_tools, None, session), node


def test_escrow_release_refuse_expire(monkeypatch, tmp_path):
    apply_env(monkeypatch, tmp_path)
    condition = condition_for(PREIMAGE)
    fulfillment = fulfillment_for(PREIMAGE)
    assert condition.startswith("A0258020") and fulfillment.startswith("A0228020")

    # Create locks XRP against the work order with a CancelAfter and the condition.
    tools, node = _tools(Ledger())
    args = {
        "destination": DESTINATION,
        "amount": "5",
        "work_order_id": "WO-1",
        "wallet_ref": "known",
        "request_id": "e1",
    }
    preview = json.loads(tools["escrow_create"](**args))
    tx = preview["transaction"]
    assert tx["TransactionType"] == "EscrowCreate" and tx["Amount"] == "5000000"
    assert tx["Condition"].startswith("A0258020") and tx["CancelAfter"] > 0
    replay = preview["replay"]
    done = json.loads(
        tools["escrow_create"](
            **args, **replay, execute=True, confirmation=confirm(preview)
        )
    )
    assert done["ledger_result"] == "tesSUCCESS"
    assert json.loads(tools["escrow_create"](**args, currency="USD")) == {
        "error": "ESCROW_ASSET_UNSUPPORTED"
    }

    # Release on acceptance submits EscrowFinish with the fulfillment.
    tools, node = _tools(Ledger(account_objects=_escrow(10**9)))
    release_args = {
        "owner": DESTINATION,
        "offer_sequence": 7,
        "condition": condition,
        "fulfillment": fulfillment,
        "wallet_ref": "known",
        "request_id": "e2",
    }
    rel = json.loads(tools["escrow_release"](**release_args))
    assert rel["transaction"]["TransactionType"] == "EscrowFinish"
    assert rel["transaction"]["Fulfillment"] == fulfillment
    rel_done = json.loads(
        tools["escrow_release"](**release_args, execute=True, confirmation=confirm(rel))
    )
    assert rel_done["ledger_result"] == "tesSUCCESS"

    # Refuse before CancelAfter: the refusal is recorded, cancel is not yet available.
    refuse_args = {
        "owner": DESTINATION,
        "offer_sequence": 7,
        "condition": condition,
        "wallet_ref": "known",
        "request_id": "e3",
    }
    early = json.loads(tools["escrow_refuse"](**refuse_args))
    assert early["refusal_recorded"] is True and early["cancelable"] is False
    assert early["cancel_available_at"] == 10**9
    assert json.loads(tools["escrow_refuse"](**refuse_args, execute=True)) == {
        "error": "ESCROW_NOT_YET_CANCELABLE"
    }

    # After CancelAfter (the ledger close time has passed it) EscrowCancel runs.
    ledger = Ledger(
        account_objects=_escrow(100), ledger={"ledger": {"close_time": 500}}
    )
    tools, node = _tools(ledger)
    status = json.loads(tools["escrow_status"](owner=DESTINATION, condition=condition))
    assert status["cancelable"] is True
    cancel = json.loads(tools["escrow_refuse"](**refuse_args))
    assert cancel["transaction"]["TransactionType"] == "EscrowCancel"
    cancelled = json.loads(
        tools["escrow_refuse"](
            **refuse_args, execute=True, confirmation=confirm(cancel)
        )
    )
    assert cancelled["ledger_result"] == "tesSUCCESS"

    # An unknown escrow is refused.
    tools, _ = _tools(Ledger(account_objects={"account_objects": []}))
    assert json.loads(
        tools["escrow_status"](owner=DESTINATION, condition=condition)
    ) == {"error": "ESCROW_NOT_FOUND"}
