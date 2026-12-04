"""Testnet is the default; mainnet is refused before any network call."""

from __future__ import annotations

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.xrpl import safety
from emerald_exchange.xrpl.client import connect

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R009")


def test_paper_testnet_default_and_production_refusal(monkeypatch):
    calls: list[str] = []

    def post(url, payload):
        calls.append(url)
        return {"result": {"status": "success"}}

    monkeypatch.delenv("XRPL_NETWORK", raising=False)
    client = connect(post=post)
    assert client.network == "testnet"
    assert safety.PRODUCTION_OPTIN_ROWS == ()

    monkeypatch.setenv("XRPL_NETWORK", "mainnet")
    monkeypatch.setenv("XRPL_PRODUCTION_OPTIN_ROW", "ANY-ROW")
    with pytest.raises(Refusal) as refused:
        connect(post=post)
    assert refused.value.code == "PRODUCTION_NOT_ENABLED"
    assert calls == []  # no network call preceded the refusal

    monkeypatch.setattr(safety, "PRODUCTION_OPTIN_ROWS", ("ROW-1",))
    monkeypatch.setenv("XRPL_PRODUCTION_OPTIN_ROW", "ROW-1")
    assert connect(post=post).network == "mainnet"
    with pytest.raises(Refusal):
        connect("nowhere", post=post)
