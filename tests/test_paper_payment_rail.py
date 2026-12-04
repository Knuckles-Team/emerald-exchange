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

    # Live needs the mode, the execution stage and an explicit operator opt-in.
    monkeypatch.setattr(
        "emerald_exchange.payments.rails.require_library", lambda m: None
    )
    with pytest.raises(Refusal) as no_opt_in:
        service.send("ledger", "dest", "1", "USD", "r3", live=True)
    assert no_opt_in.value.code == "PAYMENTS_LIVE_NOT_ENABLED"
    monkeypatch.setenv("PAYMENTS_LIVE_OPT_IN", "1")
    with pytest.raises(Refusal) as paper_mode:
        service.send("ledger", "dest", "1", "USD", "r4", live=True)
    assert paper_mode.value.code == "PAYMENTS_LIVE_NOT_ENABLED"
