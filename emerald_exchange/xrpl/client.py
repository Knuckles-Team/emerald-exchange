"""The XRP Ledger JSON-RPC client over the SDK governed HTTP client."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.xrpl.safety import DEFAULT_NETWORK, require_network

logger = logging.getLogger(__name__)

ENDPOINTS = {
    "testnet": "https://s.altnet.rippletest.net:51234/",
    "devnet": "https://s.devnet.rippletest.net:51234/",
    "mainnet": "https://xrplcluster.com/",
}

#: ``post(url, payload) -> decoded JSON``; the default is a governed httpx POST.
Post = Callable[[str, dict[str, Any]], Any]

_LEDGER_ERRORS = {"actNotFound": "ACCOUNT_NOT_FOUND"}


def _governed_post(url: str, payload: dict[str, Any]) -> Any:
    from scion_sdk.http.client import HttpClientOptions, build_http_client

    with build_http_client(HttpClientOptions(base_url=url)) as client:
        response = client.post(url, json=payload)
        response.raise_for_status()
        return response.json()


class XrplClient:
    """One connected network. ``request`` returns the ledger ``result`` unchanged."""

    def __init__(self, network: str, url: str, post: Post | None = None) -> None:
        self.network = network
        self._url = url
        self._post = post or _governed_post

    def request(self, method: str, **params: Any) -> dict[str, Any]:
        try:
            body = self._post(self._url, {"method": method, "params": [params]})
        except Exception as exc:  # transport failure: no endpoint, no body
            logger.error("Operation failed: error_type=%s", type(exc).__name__)
            raise Refusal("XRPL_UNREACHABLE") from None
        result = body.get("result") if isinstance(body, dict) else None
        if not isinstance(result, dict):
            raise Refusal("XRPL_UNREACHABLE")
        if result.get("status") == "error":
            error = str(result.get("error", "unknown"))
            raise Refusal(_LEDGER_ERRORS.get(error, "XRPL_ERROR"), error)
        return result


def connect(
    network: str | None = None,
    *,
    post: Post | None = None,
    optin_row: str | None = None,
) -> XrplClient:
    """Connect to ``network`` (default ``xrpl.network``, else testnet).

    The safety check runs first: a refused network makes no network call.
    """
    name = network or str(cfg("xrpl.network", DEFAULT_NETWORK))
    require_network(
        name,
        optin_row
        if optin_row is not None
        else str(cfg("xrpl.production_optin_row", "")),
    )
    url = str(cfg(f"xrpl.endpoint.{name}", "") or ENDPOINTS[name])
    return XrplClient(name, url, post)
