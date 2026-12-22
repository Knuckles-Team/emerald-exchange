"""The default send is simulated: no signing, no network, mode and stage reported."""

from __future__ import annotations

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.mcp.mcp_payments import default_service
from emerald_exchange.risk_guards import RiskGuard

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R013")


def test_default_send_is_simulated(monkeypatch):
    monkeypatch.setenv("PAYMENTS_PAPER_BALANCE_USD", "100")
    for key in ("PAYMENTS_MODE", "PAYMENTS_LIVE_OPT_IN"):
        monkeypatch.delenv(key, raising=False)
    service = default_service(RiskGuard())
    monkeypatch.setenv("PAYMENTS_APPROVE_ABOVE", "1000")
    sent = service.send("ledger", "dest", "40", "USD", "r1")
    assert (
        sent["simulated"] is True
        and sent["mode"] == "paper"
        and sent["stage"] == "paper"
    )
    assert sent["receipt"]["hash"].startswith("paper-")
    assert sent["receipt"]["balance_after"] == "60"
    assert service.get_balance("ledger", "USD")["balance"] == "60"
    with pytest.raises(Refusal) as short:
        service.send("paper", "dest", "100", "USD", "r2")
    assert short.value.code == "INSUFFICIENT_BALANCE"

    # Live is closed, whatever the settings say.
    for key, value in {"PAYMENTS_MODE": "live", "PAYMENTS_LIVE_OPT_IN": "1"}.items():
        monkeypatch.setenv(key, value)
    with pytest.raises(Refusal) as closed:
        service.send("ledger", "dest", "1", "USD", "r3", live=True)
    assert closed.value.code == "LIVE_CLOSED"
