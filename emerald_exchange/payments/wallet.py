"""Wallet providers: where a payment is signed, kept outside the connector.

A provider answers three questions (``address``, ``balance``, ``sign``) and
never returns or logs a seed, a key or the API credential. The default is
unset, and while it is unset every live send refuses with
``PAYMENTS_WALLET_UNSET``.

* ``server``: the provider-managed agent wallet of the exchange developer
  platform. It is reached by API key and signs inside the provider; the key
  lives in OpenBao and resolves from a ``vault://`` or ``secret://`` reference.
* ``ledger``: the XRP Ledger wallet of :mod:`emerald_exchange.xrpl.wallet`.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from typing import Any, Protocol, runtime_checkable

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


def resolve_api_key(reference: str) -> str:
    """The provider API key, resolved in memory from an OpenBao reference."""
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


class ServerWalletProvider:
    """The provider-managed agent wallet (option C)."""

    name = "server"

    def __init__(
        self,
        wallet_id: str,
        base_url: str,
        api_key_ref: str,
        transport: Transport = governed_transport,
    ) -> None:
        self._wallet_id = wallet_id
        self._base = base_url.rstrip("/")
        self._ref = api_key_ref
        self._transport = transport

    def _call(
        self, method: str, path: str, body: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {resolve_api_key(self._ref)}"}
        try:
            status, data = self._transport(
                method, f"{self._base}/wallets/{self._wallet_id}{path}", headers, body
            )
        except Exception as exc:  # transport failure: never carry provider text
            logger.error("Operation failed: error_type=%s", type(exc).__name__)
            raise Refusal("WALLET_PROVIDER_UNAVAILABLE") from None
        if status == 404:
            raise Refusal("WALLET_NOT_FOUND")
        if not 200 <= status < 300 or not isinstance(data, dict):
            raise Refusal("WALLET_PROVIDER_UNAVAILABLE")
        return scrub(data)

    def address(self) -> str:
        return str(self._call("GET", "").get("address", ""))

    def balance(self, currency: str) -> dict[str, Any]:
        found = self._call("GET", f"/balances/{currency}")
        return {"currency": currency, **found}

    def sign(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        """Have the provider sign an already-governed payload."""
        return self._call("POST", "/sign", payload)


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
        base = str(cfg("payments.wallet.base_url", "") or "")
        ref = str(cfg("payments.wallet.api_key_ref", "") or "")
        if not base or not ref:
            raise Refusal("PAYMENTS_WALLET_UNSET")
        if not wallet_id:
            raise Refusal("WALLET_NOT_FOUND")
        return ServerWalletProvider(wallet_id, base, ref, transport)
    if name == "ledger" and session is not None:
        if not wallet_id:
            raise Refusal("WALLET_NOT_FOUND")
        return LedgerWalletProvider(session, wallet_id)
    raise Refusal("PAYMENTS_WALLET_UNSET")
