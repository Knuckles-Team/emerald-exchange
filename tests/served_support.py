"""The served connector, built the one way the console script builds it."""

from __future__ import annotations

from typing import Any


def served_mcp() -> Any:
    """A fresh server of the packaged connector over a freshly built runtime."""
    from scion_sdk.connector import build_server

    from emerald_exchange.serving import runtime

    runtime.cache_clear()
    return build_server("emerald_exchange", command_args=["--transport", "stdio"])[1]
