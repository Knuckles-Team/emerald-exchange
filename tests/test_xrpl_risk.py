"""Spending limits come from the ledger trail; the kill switch refuses everything."""

from __future__ import annotations

import time
from decimal import Decimal

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.risk_guards import RiskGuard
from emerald_exchange.xrpl import attribution, risk
from emerald_exchange.xrpl.client import XrplClient
from emerald_exchange.xrpl.risk import xrpl_governor
from tests.xrpl_support import ENV, Ledger

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R008")


def _trail(drops: str, age_s: int, monkeypatch) -> dict:
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    memo = attribution.attach({}, "r")["Memos"]
    ripple = int(time.time()) - attribution.RIPPLE_EPOCH - age_s
    return {
        "transactions": [
            {
                "ledger_index": 1,
                "tx_json": {
                    "hash": "H",
                    "TransactionType": "Payment",
                    "Amount": drops,
                    "date": ripple,
                    "Memos": memo,
                },
            }
        ]
    }


def test_spending_limit_and_kill_switch(monkeypatch):
    for key in ("PER_TX_XRP", "DAILY_XRP", "PER_TX_RLUSD", "DAILY_RLUSD"):
        monkeypatch.delenv(f"XRPL_LIMITS_{key}", raising=False)
    guard = RiskGuard()
    governor = xrpl_governor(guard)
    limits = risk.xrpl_limits("XRP")
    assert (limits.per_tx, limits.daily) == (Decimal(10), Decimal(50))

    monkeypatch.setenv("XRPL_SOURCE_TAG", "7")
    monkeypatch.setenv("XRPL_AGENT_ID", "agent-1")
    ok = risk.check_spend("5", "XRP", governor=governor, approved=True)
    assert ok["admitted"] is True
    with pytest.raises(Refusal) as per_tx:
        risk.check_spend("10.5", "XRP", governor=governor, approved=True)
    assert per_tx.value.code == "SPEND_LIMIT_EXCEEDED"

    # A restart loses nothing: the trailing total is read from the recorded trail.
    client = XrplClient(
        "testnet", "x", Ledger(account_tx=_trail("45000000", 3600, monkeypatch))
    )
    with pytest.raises(Refusal) as daily:
        risk.check_spend(
            "6", "XRP", governor=governor, client=client, address="rA", approved=True
        )
    assert daily.value.code == "SPEND_LIMIT_EXCEEDED"
    assert risk.check_spend(
        "5", "XRP", governor=governor, client=client, address="rA", approved=True
    )

    # An old payment falls out of the 24-hour window.
    old = XrplClient(
        "testnet", "x", Ledger(account_tx=_trail("45000000", 3 * 86400, monkeypatch))
    )
    assert risk.check_spend(
        "6", "XRP", governor=governor, client=old, address="rA", approved=True
    )

    monkeypatch.setenv("XRPL_LIMITS_PER_TX_XRP", "99999")
    assert risk.xrpl_limits("XRP").per_tx == Decimal(10000)  # bounded to [0, 10000]

    guard.halt("test halt")
    with pytest.raises(Refusal) as halted:
        risk.check_spend("1", "XRP", governor=governor, approved=True)
    assert halted.value.code == "KILL_SWITCH_ACTIVE"
    assert "halt" in halted.value.detail
