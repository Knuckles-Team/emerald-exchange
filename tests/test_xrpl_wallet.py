"""Agent wallet create, load and sign: preview first, no seed ever returned."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_xrpl import register_xrpl_tools
from emerald_exchange.xrpl.wallet import SdkSeedStore
from tests.test_quant_bindings import _register
from tests.xrpl_support import DESTINATION, ENV, make_session

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R001"),
    pytest.mark.usefixtures("person_confirms"),
]

TX = {"TransactionType": "Payment", "Destination": DESTINATION, "Amount": "1000000"}


def test_wallet_create_load_sign_preview(monkeypatch):
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    session, node, seeds = make_session()
    tools = _register(register_xrpl_tools, None, session)

    created = json.loads(tools["wallet_create"](wallet_ref="fresh"))
    assert created["wallet_ref"] == "fresh" and created["address"].startswith("r")
    stored_seed = seeds.puts["fresh"]
    assert stored_seed not in json.dumps(created)  # the address only

    loaded = json.loads(tools["wallet_load"](wallet_ref="known"))
    assert loaded["address"] == seeds.wallet.classic_address
    assert seeds.wallet.seed not in json.dumps(loaded)

    preview = json.loads(tools["sign"](tx=TX, wallet_ref="known"))
    assert preview["signed"] is False
    assert preview["fee_drops"] == "10" and preview["sequence"] == 5
    assert preview["transaction"]["Account"] == seeds.wallet.classic_address
    assert "tx_blob" not in preview and "TxnSignature" not in preview["transaction"]
    assert seeds.wallet.seed not in json.dumps(preview)

    # Without a confirmation of this exact plan nothing is signed.
    refused = json.loads(tools["sign"](tx=TX, wallet_ref="known", preview=False))
    assert refused == {"error": "SIGN_NOT_CONFIRMED"}
    wrong = {"confirmed_by": "o", "confirmed_at_ms": 1, "plan_digest": "0" * 64}
    assert json.loads(
        tools["sign"](tx=TX, wallet_ref="known", preview=False, confirmation=wrong)
    ) == {"error": "SIGN_NOT_CONFIRMED"}

    confirmation = {
        "confirmed_by": "owner",
        "confirmed_at_ms": 1,
        "plan_digest": preview["plan_digest"],
    }
    signed = json.loads(
        tools["sign"](
            tx=TX, wallet_ref="known", preview=False, confirmation=confirmation
        )
    )
    assert signed["signed"] is True and signed["hash"]
    assert "submit" not in node.methods()  # signing never submits

    unknown = json.loads(tools["wallet_load"](wallet_ref="nobody"))
    assert unknown == {"error": "WALLET_NOT_FOUND"}


def test_scoped_auto_sign_matches_only_an_exact_entry(monkeypatch):
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    session, _, seeds = make_session()
    tools = _register(register_xrpl_tools, None, session)
    assert (
        json.loads(tools["sign"](tx=TX, wallet_ref="known", preview=False))["error"]
        == "SIGN_NOT_CONFIRMED"
    )

    entry = [
        {"operation": "xrpl.Payment", "amount": "1000000", "destination": DESTINATION}
    ]
    monkeypatch.setenv("XRPL_AUTO_SIGN", json.dumps(entry))
    assert (
        json.loads(tools["sign"](tx=TX, wallet_ref="known", preview=False))["signed"]
        is True
    )
    other = {**TX, "Amount": "2000000"}
    assert (
        json.loads(tools["sign"](tx=other, wallet_ref="known", preview=False))["error"]
        == "SIGN_NOT_CONFIRMED"
    )


def test_sdk_seed_store_refuses_writes_and_unknown_references():
    from emerald_exchange._cfg import Refusal

    store = SdkSeedStore()
    with pytest.raises(Refusal) as write:
        store.put("env://X", "seed")
    assert write.value.code == "WALLET_STORE_UNAVAILABLE"
    with pytest.raises(Refusal) as read:
        store.get("env://DEFINITELY_UNSET_SEED")
    assert read.value.code == "WALLET_NOT_FOUND"
