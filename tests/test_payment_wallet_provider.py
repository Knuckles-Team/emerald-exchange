"""Wallet providers: unset refuses, no key material leaves a provider, and the
server provider follows the provider's documented API.

The recorded responses are copied from the provider's published OpenAPI
examples (cdp-api-v2.yaml, checked 2026-12-03); no live call is made.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
from decimal import Decimal

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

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

ACCOUNT = "0x742d35Cc6634C0532925a3b844Bc454e4438f44e"
KEY_ID = "e0a5b6f8-1c2d-4e3f-8a9b-0c1d2e3f4a5b"
API_REF = "vault://kv/emerald/payments-api-key"
WALLET_REF = "vault://kv/emerald/payments-wallet-secret"
BASE = "https://api.cdp.coinbase.com/platform"

# Responses as documented by the provider's OpenAPI examples.
ACCOUNT_BODY = {
    "address": ACCOUNT,
    "name": "my-account",
    "policies": ["123e4567-e89b-12d3-a456-426614174000"],
    "createdAt": "2025-03-25T12:00:00Z",
    "updatedAt": "2025-03-26T12:00:00Z",
    "seed": "SEED-LEAK",
    "nested": {"private_key": "PK-LEAK", "ok": 1},
}
NOT_FOUND = {
    "errorType": "not_found",
    "errorMessage": "EVM account with the given address not found.",
}
BALANCES = {
    "balances": [
        {
            "amount": {"amount": "1250000000000000000", "decimals": 18},
            "token": {
                "network": "base",
                "symbol": "ETH",
                "name": "ether",
                "contractAddress": "0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE",
            },
        },
        {
            "amount": {"amount": "123456", "decimals": 6},
            "token": {
                "network": "base",
                "symbol": "USDC",
                "name": "USD Coin",
                "contractAddress": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
            },
        },
    ]
}
SENT = {
    "transactionHash": "0xf8f98fb6726fc936f24b2007df5cb20e2b8444ff3dfaa2a929335f432a9be2e7"
}
SIGNED = {
    "signedTransaction": "0x1b0c9cf8cd4554c6c6d9e7311e88f1be075d7f25b418a044f4bf2c0a42a93e21"
}
TX = "0xf86b098505d21dba00830334509431415daf58e2c6b7323b4c58712fd92952145da79018080"

_ED = Ed25519PrivateKey.generate()
_EC = ec.generate_private_key(ec.SECP256R1())
API_SECRET = base64.b64encode(
    _ED.private_bytes(
        serialization.Encoding.Raw,
        serialization.PrivateFormat.Raw,
        serialization.NoEncryption(),
    )
    + _ED.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
).decode()
WALLET_SECRET = base64.b64encode(
    _EC.private_bytes(
        serialization.Encoding.DER,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
).decode()
SECRETS = {API_REF: API_SECRET, WALLET_REF: WALLET_SECRET}


@pytest.fixture(autouse=True)
def _vault(monkeypatch):
    monkeypatch.setattr(
        "scion_sdk.credentials.runtime_references.resolve_runtime_secret_reference",
        lambda ref: SECRETS[ref],
    )


class _Rail:
    name = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple] = []

    def require_extra(self) -> None:
        return None

    def spent_24h(self, currency):
        return Decimal(0)

    def send(self, to, amount, currency, request_id, confirmation=None):
        self.sent.append((to, amount, currency, request_id))
        return {"hash": "0xhash", "sender": "0xsender", "simulated": False}


class _Transport:
    def __init__(self, replies=None, boom=False):
        self.calls: list[tuple] = []
        self.replies = replies or {}
        self.boom = boom

    def __call__(self, method, url, headers, body):
        self.calls.append((method, url, dict(headers), body))
        if self.boom:
            raise OSError(f"failed with {headers['Authorization']}")
        return self.replies.get((method, url.removeprefix(BASE)), (200, {}))


def _provider(transport, **kw):
    return ServerWalletProvider(
        ACCOUNT,
        key_id=KEY_ID,
        api_key_ref=API_REF,
        wallet_secret_ref=WALLET_REF,
        transport=transport,
        clock=lambda: 1_700_000_000,
        **kw,
    )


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
    return PaymentService(
        PaymentGovernor(RiskGuard(), stage=lambda: "bounded_autonomous"),
        {"fake": rail},
        wallet=provider,
    )


def test_unset_refuses_and_no_key_material_leaks(monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    _live_env(monkeypatch)
    rail = _Rail()
    with pytest.raises(Refusal) as unset:
        _service(rail).send("fake", "dest", "1", "USD", "r1", live=True)
    assert unset.value.code == "PAYMENTS_WALLET_UNSET" and rail.sent == []
    for bad in ("server", "ledger", "nonsense"):  # selected but not configured
        monkeypatch.setenv("PAYMENTS_WALLET_PROVIDER", bad)
        with pytest.raises(Refusal) as refused:
            select_provider()
        assert refused.value.code == "PAYMENTS_WALLET_UNSET"

    monkeypatch.setenv("PAYMENTS_WALLET_PROVIDER", "server")
    monkeypatch.setenv("PAYMENTS_WALLET_API_KEY_ID", KEY_ID)
    monkeypatch.setenv("PAYMENTS_WALLET_API_KEY_REF", API_REF)
    monkeypatch.setenv("PAYMENTS_WALLET_SECRET_REF", WALLET_REF)
    with pytest.raises(Refusal) as no_id:
        select_provider()
    assert no_id.value.code == "WALLET_NOT_FOUND"
    monkeypatch.setenv("PAYMENTS_WALLET_ID", ACCOUNT)
    monkeypatch.setenv("PAYMENTS_WALLET_BASE_URL", "http://insecure.example")
    with pytest.raises(Refusal):
        select_provider()  # plain http is refused
    monkeypatch.delenv("PAYMENTS_WALLET_BASE_URL")

    transport = _Transport(
        {
            ("GET", f"/v2/evm/accounts/{ACCOUNT}"): (200, ACCOUNT_BODY),
            ("GET", f"/v2/evm/token-balances/base-sepolia/{ACCOUNT}"): (200, BALANCES),
            ("POST", f"/v2/evm/accounts/{ACCOUNT}/sign/transaction"): (200, SIGNED),
            ("POST", f"/v2/evm/accounts/{ACCOUNT}/send/transaction"): (200, SENT),
        }
    )
    provider = select_provider(transport=transport)
    assert isinstance(provider, ServerWalletProvider) and isinstance(
        provider, WalletProvider
    )
    assert provider.address() == ACCOUNT
    assert provider.balance("usdc") == {
        "currency": "usdc",
        "amount": "123456",
        "decimals": 6,
    }
    assert provider.balance("DAI")["amount"] == "0"
    assert provider.sign({"transaction": TX}) == SIGNED
    assert provider.sign({"transaction": TX, "send": True}) == SENT
    rendered = json.dumps([provider.address(), provider.sign({"transaction": TX})])
    for leak in ("SEED-LEAK", "PK-LEAK", API_SECRET, WALLET_SECRET):
        assert leak not in rendered
    assert provider._call("GET", f"/v2/evm/accounts/{ACCOUNT}")["nested"] == {"ok": 1}

    with pytest.raises(Refusal) as missing:
        _provider(
            _Transport({("GET", f"/v2/evm/accounts/{ACCOUNT}"): (404, NOT_FOUND)})
        ).address()
    assert missing.value.code == "WALLET_NOT_FOUND"
    with pytest.raises(Refusal) as down:
        _provider(
            _Transport(
                {
                    ("GET", f"/v2/evm/accounts/{ACCOUNT}"): (
                        503,
                        {"errorType": "service_unavailable", "errorMessage": "boom"},
                    )
                }
            )
        ).address()
    assert down.value.code == "WALLET_PROVIDER_UNAVAILABLE" and "boom" not in str(
        down.value
    )
    with pytest.raises(Refusal) as broken:
        _provider(_Transport(boom=True)).address()
    assert broken.value.code == "WALLET_PROVIDER_UNAVAILABLE" and "Bearer" not in str(
        broken.value
    )
    with pytest.raises(Refusal) as env_ref:
        wallet.resolve_secret("env://PROVIDER_KEY")
    assert env_ref.value.code == "PAYMENTS_WALLET_UNSET" and "PROVIDER_KEY" not in str(
        env_ref.value
    )

    sent = _service(rail, lambda: select_provider(transport=transport)).send(
        "fake", "dest", "5", "USD", "r2", live=True
    )
    assert sent["wallet"] == "server" and sent["simulated"] is False and rail.sent
    everything = json.dumps(sent) + caplog.text
    for leak in (API_SECRET, WALLET_SECRET, "SEED-LEAK", "PK-LEAK"):
        assert leak not in everything


def test_requests_follow_the_documented_authentication():
    transport = _Transport(
        {
            ("GET", f"/v2/evm/accounts/{ACCOUNT}"): (200, ACCOUNT_BODY),
            ("POST", f"/v2/evm/accounts/{ACCOUNT}/send/transaction"): (200, SENT),
        }
    )
    provider = _provider(transport, network="base-sepolia")
    provider.address()
    provider.sign(
        {
            "transaction": TX,
            "send": True,
            "idempotency_key": "8e03978e-40d5-43e8-bc93-6894a57f9324",
        }
    )
    get, post = transport.calls

    # Reads carry only the Secret API Key bearer JWT (EdDSA, 120 seconds).
    assert "X-Wallet-Auth" not in get[2]
    bearer = get[2]["Authorization"].removeprefix("Bearer ")
    header = jwt.get_unverified_header(bearer)
    assert (header["alg"], header["typ"], header["kid"]) == (
        "EdDSA",
        "JWT",
        KEY_ID,
    ) and header["nonce"]
    claims = jwt.decode(
        bearer,
        _ED.public_key(),
        algorithms=["EdDSA"],
        audience="cdp_service",
        options={"verify_exp": False, "verify_nbf": False},
    )
    assert claims["sub"] == KEY_ID and claims["iss"] == "cdp"
    assert claims["exp"] - claims["nbf"] == 120
    assert (
        claims["uri"] == f"GET api.cdp.coinbase.com/platform/v2/evm/accounts/{ACCOUNT}"
    )

    # A POST adds the Wallet Authentication JWT (ES256) bound to the body.
    assert post[0] == "POST" and post[3] == {
        "transaction": TX,
        "network": "base-sepolia",
    }
    assert post[2]["X-Idempotency-Key"] == "8e03978e-40d5-43e8-bc93-6894a57f9324"
    token = post[2]["X-Wallet-Auth"]
    assert jwt.get_unverified_header(token) == {"alg": "ES256", "typ": "JWT"}
    wallet_claims = jwt.decode(
        token,
        _EC.public_key(),
        algorithms=["ES256"],
        options={"verify_exp": False, "verify_nbf": False, "verify_iat": False},
    )
    assert wallet_claims["uris"] == [
        f"POST api.cdp.coinbase.com/platform/v2/evm/accounts/{ACCOUNT}/send/transaction"
    ]
    canonical = json.dumps(post[3], separators=(",", ":"), sort_keys=True).encode()
    assert wallet_claims["reqHash"] == hashlib.sha256(canonical).hexdigest()
    assert (
        wallet_claims["iat"] == wallet_claims["nbf"] == 1_700_000_000
        and wallet_claims["jti"]
    )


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
