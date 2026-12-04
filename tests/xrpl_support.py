"""A recorded XRP Ledger node and an in-memory session for the XRPL tests."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from xrpl.wallet import Wallet

from emerald_exchange._cfg import Refusal
from emerald_exchange.risk_guards import RiskGuard
from emerald_exchange.xrpl.client import XrplClient
from emerald_exchange.xrpl.risk import xrpl_governor
from emerald_exchange.xrpl.session import XrplSession

DESTINATION = "rPT1Sjq2YGrBMTttX4GZHjKu9dyfzbpAYe"
ISSUER = "rQhWct2fv4Vc4KRjRgMrxa8xPN9Zx9iLKV"
RLUSD = "524C555344000000000000000000000000000000"

ENV = {"XRPL_SOURCE_TAG": "7777", "XRPL_AGENT_ID": "agent-1"}


class Ledger:
    """Recorded node replies keyed by JSON-RPC method; every request is recorded."""

    def __init__(self, **handlers: Any) -> None:
        self.requests: list[tuple[str, dict[str, Any]]] = []
        self.handlers: dict[str, Any] = {
            "fee": {"drops": {"open_ledger_fee": "10"}, "ledger_current_index": 100},
            "account_info": {"account_data": {"Sequence": 5, "Balance": "100000000"}},
            "submit": {"engine_result": "tesSUCCESS"},
            "account_lines": {"lines": []},
            "account_tx": {"transactions": []},
            "ledger": {"ledger": {"close_time": 1}},
            **handlers,
        }

    def __call__(self, url: str, payload: dict[str, Any]) -> dict[str, Any]:
        method = payload["method"]
        params = payload["params"][0]
        self.requests.append((method, params))
        handler = self.handlers[method]
        result = handler(params) if callable(handler) else handler
        if isinstance(result, Exception):
            raise result
        return {"result": {"status": "success", **result}}

    def methods(self) -> list[str]:
        return [method for method, _ in self.requests]


class MemorySeeds:
    """A seed store with a single wallet; the seed never leaves it."""

    def __init__(self) -> None:
        self.wallet = Wallet.create()
        self.puts: dict[str, str] = {}

    def get(self, ref: str) -> str:
        if ref == "known" or ref in self.puts:
            return self.wallet.seed if ref == "known" else self.puts[ref]
        raise Refusal("WALLET_NOT_FOUND")

    def put(self, ref: str, seed: str) -> None:
        self.puts[ref] = seed


def make_session(
    ledger: Callable[..., Any] | None = None,
    risk_guard: RiskGuard | None = None,
    network: str = "testnet",
    seeds: MemorySeeds | None = None,
) -> tuple[XrplSession, Ledger, MemorySeeds]:
    node = ledger or Ledger()
    guard = risk_guard or RiskGuard()
    store = seeds or MemorySeeds()
    session = XrplSession(
        guard,
        xrpl_governor(guard),
        store,
        lambda: XrplClient(network, "http://recorded.invalid/", node),
    )
    return session, node, store  # type: ignore[return-value]


def confirm(preview: dict[str, Any]) -> dict[str, Any]:
    """A confirmation of exactly the plan a preview returned."""
    return {
        "confirmed_by": "owner",
        "confirmed_at_ms": 1,
        "plan_digest": preview["plan_digest"],
    }


def apply_env(monkeypatch, tmp_path) -> None:
    from scion_sdk.writeback_sinks import governed

    for key, value in {**ENV, "EMERALD_ENABLE_XRPL_WRITE": "1"}.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(governed, "ledger_root", lambda: tmp_path)


def served():
    """(tool names, prompt names, resource uris) of the packaged server."""
    import asyncio
    import importlib
    from unittest.mock import patch

    from fastmcp import Client, FastMCP

    module = importlib.import_module("emerald_exchange.mcp_server")
    with patch("sys.argv", ["emerald-exchange", "--transport", "stdio"]):
        result = module.get_mcp_instance()
    server = (
        result
        if isinstance(result, FastMCP)
        else next(v for v in result if isinstance(v, FastMCP))
    )

    async def listing():
        async with Client(server) as client:
            return (
                {t.name for t in await client.list_tools()},
                {p.name for p in await client.list_prompts()},
                {str(r.uri) for r in await client.list_resources()},
            )

    return asyncio.run(listing())


class Http:
    """A recorded paywalled resource: the first call is a 402, later calls follow ``then``."""

    def __init__(
        self, then=(200, "paid content"), challenge_id="ch-1", amount="3"
    ) -> None:
        self.calls: list[dict] = []
        self.then = then
        self.headers = {
            "X-Payment-Amount": amount,
            "X-Payment-Currency": "RLUSD",
            "X-Payment-Recipient": DESTINATION,
            "X-Payment-Chain": "xrpl",
            "X-Payment-Challenge-Id": challenge_id,
        }

    def __call__(self, method, url, headers, timeout):
        self.calls.append({"method": method, "url": url, "headers": dict(headers)})
        if not headers:
            return 402, self.headers, ""
        status, body = self.then
        return status, ({"X-Payment-Error": "bad proof"} if status == 402 else {}), body
