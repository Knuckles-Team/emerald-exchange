"""Connector settings keyed the way the configuration document names them.

``xrpl.limits.per_tx_xrp`` reads the environment name ``XRPL_LIMITS_PER_TX_XRP``
(``scion_sdk.config.load_config`` projects the document into the environment).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from scion_sdk.config import setting


def cfg(key: str, default: Any = None, cast: Callable[[str], Any] | None = None) -> Any:
    """Read one dotted configuration key through the SDK accessor."""
    return setting(key.upper().replace(".", "_"), default, cast)


class Refusal(RuntimeError):
    """A closed refusal. ``code`` is the stable, machine-readable reason."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(code if not detail else f"{code}: {detail}")


def refusal_payload(exc: Refusal) -> dict[str, Any]:
    """The tool payload for one refusal; never carries provider text."""
    payload: dict[str, Any] = {"error": exc.code}
    if exc.detail:
        payload["detail"] = exc.detail
    return payload
