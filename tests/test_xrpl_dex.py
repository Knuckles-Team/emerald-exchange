"""DEX offers and AMM swaps: preview, impact field and each refusal."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_xrpl import register_xrpl_tools
from tests import recorded_engine
from tests.test_quant_bindings import _register
from tests.xrpl_support import ISSUER, RLUSD, Ledger, apply_env, confirm, make_session

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R005"),
    pytest.mark.usefixtures("person_confirms"),
]

USD = {"currency": "USD", "issuer": ISSUER, "value": "5"}
BOOK = {"offers": [{"TakerGets": "1000000", "TakerPays": USD, "quality": "5"}]}
PATHS = {
    "alternatives": [{"paths_computed": [[{"currency": "USD", "issuer": ISSUER}]]}]
}
MARKET = {"daily_volatility": 0.02, "average_daily_volume": 1000.0}


def _tools(monkeypatch, tmp_path, **handlers):
    apply_env(monkeypatch, tmp_path)
    session, node, _ = make_session(Ledger(**handlers))
    return _register(register_xrpl_tools, None, session), node


def test_dex_offer_and_amm_swap(monkeypatch, tmp_path):
    tools, node = _tools(
        monkeypatch,
        tmp_path,
        account_offers={"offers": [{"seq": 11}]},
        book_offers=BOOK,
        ripple_path_find=PATHS,
    )
    engine = recorded_engine.install(monkeypatch, {"finance.market_impact": 0.0042})
    base = {"wallet_ref": "known", "market": MARKET}

    preview = json.loads(
        tools["offer_create"](
            taker_pays=USD, taker_gets="2000000", request_id="o1", **base
        )
    )
    assert preview["transaction"]["TransactionType"] == "OfferCreate"
    assert preview["price_impact"] == {"impact": 0.0042}
    assert engine.calls[0][1]["daily_volatility"] == 0.02
    done = json.loads(
        tools["offer_create"](
            taker_pays=USD,
            taker_gets="2000000",
            request_id="o1",
            **base,
            execute=True,
            confirmation=confirm(preview),
        )
    )
    assert done["ledger_result"] == "tesSUCCESS"

    cancel = json.loads(
        tools["offer_cancel"](offer_sequence=11, wallet_ref="known", request_id="o2")
    )
    assert cancel["transaction"]["OfferSequence"] == 11
    assert json.loads(
        tools["offer_cancel"](offer_sequence=99, wallet_ref="known", request_id="o3")
    ) == {"error": "OFFER_NOT_FOUND"}

    book = json.loads(tools["book_offers"](taker_gets="1000000", taker_pays=USD))
    assert book["offers"] == BOOK["offers"]

    swap = json.loads(
        tools["amm_swap"](deliver=USD, send_max="3000000", request_id="s1", **base)
    )
    tx = swap["transaction"]
    assert (
        tx["SendMax"] == "3000000"
        and tx["Paths"]
        and tx["TransactionType"] == "Payment"
    )
    assert swap["price_impact"] == {"impact": 0.0042}
    swapped = json.loads(
        tools["amm_swap"](
            deliver=USD,
            send_max="3000000",
            request_id="s1",
            **base,
            execute=True,
            confirmation=confirm(swap),
        )
    )
    assert swapped["ledger_result"] == "tesSUCCESS"

    # Without the engine only the impact field reports engine_unavailable.
    recorded_engine.uninstall(monkeypatch)
    degraded = json.loads(
        tools["offer_create"](
            taker_pays=USD, taker_gets="2000000", request_id="o4", **base
        )
    )
    assert degraded["price_impact"] == {"error": "engine_unavailable"}
    assert degraded["transaction"]["TransactionType"] == "OfferCreate"


def test_dex_refusals(monkeypatch, tmp_path):
    tools, _ = _tools(monkeypatch, tmp_path, ripple_path_find={"alternatives": []})
    swap = json.loads(
        tools["amm_swap"](
            deliver=USD, send_max="1000000", wallet_ref="known", request_id="s"
        )
    )
    assert swap == {"error": "NO_PATH"}
    big = {"currency": RLUSD, "issuer": ISSUER, "value": "11"}
    over = json.loads(
        tools["offer_create"](
            taker_pays="1000000", taker_gets=big, wallet_ref="known", request_id="o"
        )
    )
    assert over == {"error": "SPEND_LIMIT_EXCEEDED"}
