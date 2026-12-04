"""XRPL resources: ``xrpl://docs``, ``xrpl://endpoints``, ``xrpl://fees``, ``xrpl://status``.

Docs and endpoints are packaged files. Fees and status call ``server_info`` and
refresh when older than ``xrpl.resources.ttl_s`` (default 30, [5, 600] seconds).
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from importlib.resources import files
from typing import Any

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.xrpl.client import XrplClient, connect

_TTL_BOUNDS = (5, 600)
_TTL_DEFAULT = 30
PACKAGED = {"docs": "docs.md", "endpoints": "endpoints.json"}


def ttl_seconds() -> int:
    return min(
        max(int(cfg("xrpl.resources.ttl_s", _TTL_DEFAULT)), _TTL_BOUNDS[0]),
        _TTL_BOUNDS[1],
    )


def packaged(name: str) -> str:
    """One packaged resource file."""
    return (
        files("emerald_exchange.xrpl").joinpath("resources", PACKAGED[name]).read_text()
    )


class LiveResources:
    """``server_info`` snapshots refreshed after the TTL."""

    def __init__(
        self,
        connector: Callable[[], XrplClient] = connect,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._connector = connector
        self._clock = clock
        self._cached: tuple[float, dict[str, Any]] | None = None

    def server_info(self) -> dict[str, Any]:
        now = self._clock()
        if self._cached is None or now - self._cached[0] >= ttl_seconds():
            info = self._connector().request("server_info")["info"]
            self._cached = (now, info)
        return self._cached[1]

    def fees(self) -> dict[str, Any]:
        info = self.server_info()
        ledger = info.get("validated_ledger", {})
        return {
            "base_fee_xrp": ledger.get("base_fee_xrp"),
            "reserve_base_xrp": ledger.get("reserve_base_xrp"),
            "reserve_inc_xrp": ledger.get("reserve_inc_xrp"),
            "load_factor": info.get("load_factor"),
        }

    def status(self) -> dict[str, Any]:
        info = self.server_info()
        return {
            "server_state": info.get("server_state"),
            "complete_ledgers": info.get("complete_ledgers"),
            "validated_ledger": info.get("validated_ledger", {}).get("seq"),
            "network_id": info.get("network_id"),
        }


def _live(fn: Callable[[], dict[str, Any]]) -> str:
    try:
        return json.dumps(fn())
    except Refusal as exc:
        return json.dumps({"error": exc.code})


def register_resources(mcp: Any, live: LiveResources | None = None) -> None:
    """Serve the four ``xrpl://`` resources.

    They are one resource template, ``xrpl://{name}``: a read of ``xrpl://docs``,
    ``endpoints``, ``fees`` or ``status`` resolves, while ``resources/list`` stays
    free of live entries (the SDK artifact capture accepts only its own schemes
    there and would call the node for ``fees`` and ``status``).
    """
    state = live or LiveResources()
    readers: dict[str, Callable[[], str]] = {
        "docs": lambda: packaged("docs"),
        "endpoints": lambda: packaged("endpoints"),
        "fees": lambda: _live(state.fees),
        "status": lambda: _live(state.status),
    }

    @mcp.resource("xrpl://{name}", mime_type="text/plain")
    def xrpl_resource(name: str) -> str:
        """XRPL docs, endpoints, current fees and node status."""
        try:
            return readers[name]()
        except KeyError:
            return json.dumps({"error": "XRPL_RESOURCE_UNKNOWN"})
