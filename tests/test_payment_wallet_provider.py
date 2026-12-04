"""Wallet providers: unset refuses, and no key material ever leaves a provider."""

from __future__ import annotations

import json
import logging

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.payments import wallet
from emerald_exchange.payments.governor import PaymentGovernor
from emerald_exchange.payments.service import PaymentService
from emerald_exchange.payments.wallet import (
    ServerWalletProvider,
    WalletProvider,
    select_provider,
)
from emerald_exchange.risk_guards import RiskGuard

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R011")

API_KEY = "KEY-0123456789-super-secret"
REF = "vault://kv/emerald/payments-wallet"


class _Rail:
    name = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple] = []

    def require_extra(self) -> None:
        return None

    def spent_24h(self, currency):
        from decimal import Decimal

        return Decimal(0)

    def send(self, to, amount, currency, request_id, confirmation=None):
        self.sent.append((to, amount, currency, request_id))
        return {"hash": "0xhash", "sender": "0xsender", "simulated": False}


def _live_env(monkeypatch):
    for key, value in {
        "PAYMENTS_MODE": "live",
        "PAYMENTS_LIVE_OPT_IN": "1",
        "PAYMENTS_LIMITS_PER_TX_USD": "10",
        "PAYMENTS_LIMITS_DAILY_USD": "50",
    }.items():
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("PAYMENTS_WALLET_PROVIDER", raising=False)


def _service(rail, provider=None):
    governor = PaymentGovernor(RiskGuard(), stage=lambda: "bounded_autonomous")
    return PaymentService(governor, {"fake": rail}, wallet=provider)


class _Transport:
    def __init__(self, status=200, body=None, boom=False):
        self.calls: list[tuple] = []
        self.status, self.boom = status, boom
        self.body = (
            body
            if body is not None
            else {
                "address": "0xabc",
                "balance": "7",
                "seed": "SEED-LEAK",
                "private_key": "PK-LEAK",
                "signature": "0xsig",
                "nested": {"mnemonic": "MN-LEAK", "ok": 1},
            }
        )

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, dict(headers), body))
        if self.boom:
            raise OSError(f"connection failed with {headers['Authorization']}")
        return self.status, self.body


def test_unset_refuses_and_no_key_material_leaks(monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    _live_env(monkeypatch)
    rail = _Rail()

    # While the provider is unset every live send refuses and nothing is sent.
    with pytest.raises(Refusal) as unset:
        _service(rail).send("fake", "dest", "1", "USD", "r1", live=True)
    assert unset.value.code == "PAYMENTS_WALLET_UNSET" and rail.sent == []
    for bad in ("server", "ledger", "nonsense"):  # selected but not configured
        monkeypatch.setenv("PAYMENTS_WALLET_PROVIDER", bad)
        with pytest.raises(Refusal) as refused:
            select_provider()
        assert refused.value.code == "PAYMENTS_WALLET_UNSET"

    # The server provider reads its key from an OpenBao reference, in memory.
    monkeypatch.setattr(
        "scion_sdk.credentials.runtime_references.resolve_runtime_secret_reference",
        lambda ref: API_KEY,
    )
    monkeypatch.setenv("PAYMENTS_WALLET_PROVIDER", "server")
    monkeypatch.setenv("PAYMENTS_WALLET_BASE_URL", "https://provider.example/v1")
    monkeypatch.setenv("PAYMENTS_WALLET_API_KEY_REF", REF)
    with pytest.raises(Refusal) as no_id:
        select_provider()
    assert no_id.value.code == "WALLET_NOT_FOUND"
    monkeypatch.setenv("PAYMENTS_WALLET_ID", "w-1")
    transport = _Transport()
    provider = select_provider(transport=transport)
    assert isinstance(provider, ServerWalletProvider) and isinstance(
        provider, WalletProvider
    )

    assert provider.address() == "0xabc"
    assert provider.balance("USD")["balance"] == "7"
    signed = provider.sign({"to": "dest", "amount": "1"})
    assert signed["signature"] == "0xsig"
    rendered = json.dumps([provider.balance("USD"), signed])
    for leak in ("SEED-LEAK", "PK-LEAK", "MN-LEAK", API_KEY):
        assert leak not in rendered
    assert signed["nested"] == {"ok": 1}
    # The key travels only in the request header, and only to the provider URL.
    assert all(c[2]["Authorization"] == f"Bearer {API_KEY}" for c in transport.calls)
    assert all(
        c[1].startswith("https://provider.example/v1/wallets/w-1")
        for c in transport.calls
    )

    # Unknown wallet, provider failure and transport failure carry no provider text or key.
    with pytest.raises(Refusal) as missing:
        ServerWalletProvider(
            "w-x", "https://p.example", REF, _Transport(404, {})
        ).address()
    assert missing.value.code == "WALLET_NOT_FOUND"
    with pytest.raises(Refusal) as down:
        ServerWalletProvider(
            "w-1", "https://p.example", REF, _Transport(500, {"error": "boom"})
        ).address()
    assert down.value.code == "WALLET_PROVIDER_UNAVAILABLE" and "boom" not in str(
        down.value
    )
    with pytest.raises(Refusal) as broken:
        ServerWalletProvider(
            "w-1", "https://p.example", REF, _Transport(boom=True)
        ).address()
    assert broken.value.code == "WALLET_PROVIDER_UNAVAILABLE" and API_KEY not in str(
        broken.value
    )

    # A reference that is not an OpenBao one is refused without naming it.
    with pytest.raises(Refusal) as env_ref:
        wallet.resolve_api_key("env://PROVIDER_KEY")
    assert env_ref.value.code == "PAYMENTS_WALLET_UNSET" and "PROVIDER_KEY" not in str(
        env_ref.value
    )

    # A governed live send goes through the selected provider and reports it.
    sent = _service(rail, lambda: select_provider(transport=transport)).send(
        "fake", "dest", "5", "USD", "r2", live=True
    )
    assert sent["wallet"] == "server" and sent["simulated"] is False and rail.sent
    assert API_KEY not in json.dumps(sent) and API_KEY not in caplog.text
    assert not any(leak in caplog.text for leak in ("SEED-LEAK", "PK-LEAK", "MN-LEAK"))


def test_ledger_provider_returns_the_address_only(monkeypatch):
    from tests.xrpl_support import ENV, Ledger, make_session

    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    session, _, seeds = make_session(Ledger())
    monkeypatch.setenv("PAYMENTS_WALLET_PROVIDER", "ledger")
    monkeypatch.setenv("PAYMENTS_WALLET_ID", "known")
    provider = select_provider(session=session)
    assert provider.address() == seeds.wallet.classic_address
    assert provider.balance("XRP")["balance"] == "100000000"
    assert seeds.wallet.seed not in json.dumps(
        [provider.address(), provider.balance("XRP")]
    )
