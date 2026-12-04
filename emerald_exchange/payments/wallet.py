"""Wallet providers: where a payment is signed, kept outside the connector.

A provider answers three questions (``address``, ``balance``, ``sign``) and
never returns or logs a seed, a key or the API credential. The default is
unset, and while it is unset every live send refuses with
``PAYMENTS_WALLET_UNSET``.

* ``server``: the provider-managed server wallet of the exchange developer
  platform. It is reached with a Secret API Key (bearer JWT) and a Wallet
  Secret (``X-Wallet-Auth`` JWT on every POST) and signs inside the provider.
  Both secrets live in OpenBao and resolve from ``vault://`` or ``secret://``
  references; only the key id is plain configuration.
* ``ledger``: the XRP Ledger wallet of :mod:`emerald_exchange.xrpl.wallet`.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Mapping
from typing import Any, Protocol, runtime_checkable
from urllib.parse import urlparse

from emerald_exchange._cfg import Refusal, cfg

logger = logging.getLogger(__name__)

#: Response fields that could carry key material; they never leave a provider.
_SECRET_FIELDS = frozenset(
    {"seed", "private_key", "privatekey", "secret", "mnemonic", "api_key"}
)

#: ``transport(method, url, headers, body) -> (status, decoded JSON)``
Transport = Callable[
    [str, str, Mapping[str, str], Mapping[str, Any] | None], tuple[int, Any]
]


@runtime_checkable
class WalletProvider(Protocol):
    name: str

    def address(self) -> str: ...
    def balance(self, currency: str) -> dict[str, Any]: ...
    def sign(self, payload: Mapping[str, Any]) -> dict[str, Any]: ...


def scrub(value: Any) -> Any:
    """Drop every key-material field from a provider response."""
    if isinstance(value, dict):
        return {
            k: scrub(v)
            for k, v in value.items()
            if str(k).lower() not in _SECRET_FIELDS
        }
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


def governed_transport(
    method: str, url: str, headers: Mapping[str, str], body: Mapping[str, Any] | None
) -> tuple[int, Any]:
    """One request through the SDK governed HTTP client."""
    from scion_sdk.http.client import HttpClientOptions, build_http_client

    with build_http_client(HttpClientOptions(base_url=url)) as client:
        response = client.request(method, url, headers=dict(headers), json=body)
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, None


def resolve_secret(reference: str) -> str:
    """A provider credential, resolved in memory from an OpenBao reference."""
    from scion_sdk.credentials.runtime_references import (
        RuntimeSecretReferenceError,
        resolve_runtime_secret_reference,
    )

    if not reference.startswith(("vault://", "secret://")):
        raise Refusal("PAYMENTS_WALLET_UNSET")
    try:
        return resolve_runtime_secret_reference(reference)
    except (RuntimeSecretReferenceError, ValueError):
        raise Refusal("PAYMENTS_WALLET_UNSET") from None


def _jwt() -> Any:
    try:
        import jwt  # PyJWT, from the 'payments' extra
    except ImportError:
        raise Refusal(
            "PAYMENTS_EXTRA_MISSING", "install the 'payments' extra"
        ) from None
    return jwt


def bearer_token(
    key_id: str, key_secret: str, method: str, host_path: str, now: int
) -> str:
    """The Secret API Key bearer JWT (EdDSA, 120 seconds) for one request."""
    import base64
    import secrets

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    seed = base64.b64decode(key_secret)[:32]
    return _jwt().encode(
        {
            "sub": key_id,
            "iss": "cdp",
            "aud": ["cdp_service"],
            "nbf": now,
            "exp": now + 120,
            "uri": f"{method} {host_path}",
        },
        Ed25519PrivateKey.from_private_bytes(seed),
        algorithm="EdDSA",
        headers={"kid": key_id, "typ": "JWT", "nonce": secrets.token_hex(8)},
    )


def wallet_token(
    wallet_secret: str,
    method: str,
    host_path: str,
    body: Mapping[str, Any] | None,
    now: int,
) -> str:
    """The Wallet Authentication JWT (ES256, 1 minute) a POST requires."""
    import base64
    import hashlib
    import json
    import uuid

    from cryptography.hazmat.primitives import serialization

    claims: dict[str, Any] = {
        "iat": now,
        "nbf": now,
        "jti": uuid.uuid4().hex,
        "uris": [f"{method} {host_path}"],
    }
    if body:
        canonical = json.dumps(body, separators=(",", ":"), sort_keys=True).encode(
            "utf-8"
        )
        claims["reqHash"] = hashlib.sha256(canonical).hexdigest()
    key = serialization.load_der_private_key(
        base64.b64decode(wallet_secret), password=None
    )
    return _jwt().encode(claims, key, algorithm="ES256", headers={"typ": "JWT"})


DEFAULT_BASE_URL = "https://api.cdp.coinbase.com/platform"


class ServerWalletProvider:
    """The provider-managed server wallet (option C): an EVM account signed in the provider.

    Shapes follow the provider's published OpenAPI document (research.md,
    "Wallet provider API"): ``GET /v2/evm/accounts/{address}``,
    ``GET /v2/evm/token-balances/{network}/{address}``,
    ``POST /v2/evm/accounts/{address}/sign/transaction`` and
    ``POST /v2/evm/accounts/{address}/send/transaction``.
    """

    name = "server"

    def __init__(
        self,
        account: str,
        *,
        key_id: str,
        api_key_ref: str,
        wallet_secret_ref: str,
        network: str = "base-sepolia",
        base_url: str = DEFAULT_BASE_URL,
        transport: Transport = governed_transport,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self._account = account
        self._key_id = key_id
        self._api_ref = api_key_ref
        self._wallet_ref = wallet_secret_ref
        self._network = network
        self._base = base_url.rstrip("/")
        self._transport = transport
        self._clock = clock

    def _call(
        self,
        method: str,
        path: str,
        body: Mapping[str, Any] | None = None,
        idempotency_key: str = "",
    ) -> dict[str, Any]:
        url = f"{self._base}{path}"
        parsed = urlparse(url)
        host_path = f"{parsed.netloc}{parsed.path}"
        now = int(self._clock())
        headers = {
            "Authorization": "Bearer "
            + bearer_token(
                self._key_id, resolve_secret(self._api_ref), method, host_path, now
            )
        }
        if method == "POST":
            headers["X-Wallet-Auth"] = wallet_token(
                resolve_secret(self._wallet_ref), method, host_path, body, now
            )
            if idempotency_key:
                headers["X-Idempotency-Key"] = idempotency_key
        try:
            status, data = self._transport(method, url, headers, body)
        except Exception as exc:  # transport failure: never carry provider text
            logger.error("Operation failed: error_type=%s", type(exc).__name__)
            raise Refusal("WALLET_PROVIDER_UNAVAILABLE") from None
        if status == 404:
            raise Refusal("WALLET_NOT_FOUND")
        if not 200 <= status < 300 or not isinstance(data, dict):
            raise Refusal("WALLET_PROVIDER_UNAVAILABLE")
        return scrub(data)

    def address(self) -> str:
        return str(
            self._call("GET", f"/v2/evm/accounts/{self._account}").get("address", "")
        )

    def balance(self, currency: str) -> dict[str, Any]:
        found = self._call(
            "GET", f"/v2/evm/token-balances/{self._network}/{self._account}"
        )
        for item in found.get("balances", []):
            if str(item.get("token", {}).get("symbol", "")).upper() == currency.upper():
                return {"currency": currency, **item["amount"]}
        return {"currency": currency, "amount": "0", "decimals": 0}

    def sign(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        """Sign (``signedTransaction``) or, with ``send``, sign and broadcast (``transactionHash``).

        ``payload["transaction"]`` is the RLP-encoded transaction hex of an
        already-governed send.
        """
        body: dict[str, Any] = {"transaction": str(payload["transaction"])}
        key = str(payload.get("idempotency_key", ""))
        if payload.get("send"):
            body["network"] = self._network
            return self._call(
                "POST", f"/v2/evm/accounts/{self._account}/send/transaction", body, key
            )
        return self._call(
            "POST", f"/v2/evm/accounts/{self._account}/sign/transaction", body, key
        )


class LedgerWalletProvider:
    """The XRP Ledger wallet; the seed stays in the secret store."""

    name = "ledger"

    def __init__(self, session: Any, wallet_ref: str) -> None:
        self._session = session
        self._ref = wallet_ref

    def address(self) -> str:
        from emerald_exchange.xrpl.wallet import load_wallet

        return str(load_wallet(self._session.store, self._ref).classic_address)

    def balance(self, currency: str) -> dict[str, Any]:
        from emerald_exchange.xrpl import account

        info = account.account_info(self._session.client(), self.address())
        return {
            "currency": currency,
            "balance": info["account_data"]["Balance"],
            "unit": "drops",
        }

    def sign(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        from emerald_exchange.xrpl import wallet

        return wallet.sign(
            payload["tx"],
            self._ref,
            store=self._session.store,
            client=self._session.client(),
            preview=False,
            confirmation=payload.get("confirmation"),
        )


def select_provider(
    *, session: Any = None, transport: Transport = governed_transport
) -> WalletProvider:
    """The provider named by ``payments.wallet_provider``; unset refuses."""
    name = str(cfg("payments.wallet_provider", "") or "")
    wallet_id = str(cfg("payments.wallet.id", "") or "")
    if name == "server":
        key_id = str(cfg("payments.wallet.api_key_id", "") or "")
        api_ref = str(cfg("payments.wallet.api_key_ref", "") or "")
        secret_ref = str(cfg("payments.wallet.secret_ref", "") or "")
        base = str(cfg("payments.wallet.base_url", "") or DEFAULT_BASE_URL)
        if not (key_id and api_ref and secret_ref) or not base.startswith("https://"):
            raise Refusal("PAYMENTS_WALLET_UNSET")
        if not wallet_id:
            raise Refusal("WALLET_NOT_FOUND")
        return ServerWalletProvider(
            wallet_id,
            key_id=key_id,
            api_key_ref=api_ref,
            wallet_secret_ref=secret_ref,
            network=str(cfg("payments.wallet.network", "base-sepolia")),
            base_url=base,
            transport=transport,
        )
    if name == "ledger" and session is not None:
        if not wallet_id:
            raise Refusal("WALLET_NOT_FOUND")
        return LedgerWalletProvider(session, wallet_id)
    raise Refusal("PAYMENTS_WALLET_UNSET")
