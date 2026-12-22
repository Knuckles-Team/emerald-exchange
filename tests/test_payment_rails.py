"""Rails register by name; a send names its rail; there is no default or fallback."""

from __future__ import annotations

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.payments.governor import PaymentGovernor
from emerald_exchange.payments.rails import (
    LedgerRail,
    PaperRail,
    PaymentRail,
    StablecoinRail,
)
from emerald_exchange.payments.service import PaymentService
from emerald_exchange.risk_guards import RiskGuard

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R009")


def test_rails_register_and_send_names_rail(monkeypatch):
    monkeypatch.setenv("PAYMENTS_PAPER_BALANCE_USD", "10")
    sent: list[tuple] = []

    def signer(to, amount, currency, request_id):
        sent.append((to, amount, currency, request_id))
        return {"hash": "0xabc", "sender": "0xsender"}

    service = PaymentService(
        PaymentGovernor(RiskGuard()),
        {"paper": PaperRail(), "stablecoin": StablecoinRail(signer)},
    )
    for rail in (PaperRail(), StablecoinRail(signer), LedgerRail(None, "w")):
        assert isinstance(rail, PaymentRail) or {
            "quote",
            "send",
            "status",
            "balance",
        } <= set(dir(rail))

    with pytest.raises(Refusal) as unknown:
        service.send("nope", "dest", "1", "USD", "r1")
    assert unknown.value.code == "PAYMENTS_RAIL_UNKNOWN"
    with pytest.raises(TypeError):
        service.send(to="dest", amount="1", currency="USD", request_id="r")

    paper = service.send("paper", "dest", "1", "USD", "r2", approved=True)
    assert paper["rail"] == "paper" and paper["simulated"] is True
    assert sent == []  # a paper send touches no signer


@pytest.mark.usefixtures("person_confirms")
def test_ledger_rail_wraps_the_xrpl_path_unchanged(monkeypatch, tmp_path):
    from emerald_exchange.risk_guards import RiskGuard as Guard
    from tests.xrpl_support import DESTINATION, Ledger, apply_env, make_session

    apply_env(monkeypatch, tmp_path)
    session, node, _ = make_session(Ledger())
    rail = LedgerRail(session, "known")
    quote = rail.quote(DESTINATION, "1", "XRP")
    assert quote["fee_drops"] == "10" and "submit" not in node.methods()
    from tests.xrpl_support import confirm

    plan = rail._pay(DESTINATION, "1", "XRP", "r", False, None)
    done = rail.send(DESTINATION, "1", "XRP", "r", confirm(plan))
    assert (
        done["ledger_result"] == "tesSUCCESS"
        and done["reference"]
        and done["simulated"] is False
    )
    assert Guard
