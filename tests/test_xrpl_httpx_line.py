"""The XRPL payments stack runs on the overridden httpx line (CONN-EMERALD-EXCHANGE-XRPL-R014)."""

from __future__ import annotations

import asyncio
import json
import tomllib
from importlib.metadata import version
from pathlib import Path
from typing import Any

import httpx
import pytest
from xrpl.asyncio.clients import AsyncJsonRpcClient, json_rpc_base
from xrpl.asyncio.wallet import wallet_generation
from xrpl.models.requests import AccountInfo

ROOT = Path(__file__).resolve().parents[1]
URL = "https://recorded.invalid/"
ACCOUNT = "rPT1Sjq2YGrBMTttX4GZHjKu9dyfzbpAYe"
ACCOUNT_INFO_RESULT = {
    "account_data": {"Account": ACCOUNT, "Balance": "100000000"},
    "ledger_index": 42,
    "validated": False,
    "status": "success",
}


def _version_tuple(value: str) -> tuple[int, int, int]:
    parts = value.split(".")
    return int(parts[0]), int(parts[1]), int(parts[2].split("+")[0])


def _locked_httpx_versions() -> list[str]:
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    return [
        package["version"] for package in lock["package"] if package["name"] == "httpx"
    ]


# spec: CONN-EMERALD-EXCHANGE-XRPL-R014
@pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R014")
def test_the_xrpl_json_rpc_client_round_trips_on_the_overridden_httpx_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    manifest = tomllib.loads((ROOT / "pyproject.toml").read_text())
    overrides = manifest["tool"]["uv"]["override-dependencies"]
    assert "httpx>=0.29.0" in overrides, "the httpx override is gone"

    locked = _locked_httpx_versions()
    assert locked, "the lock resolves no httpx"
    assert all(_version_tuple(item) >= (0, 29, 0) for item in locked)
    assert _version_tuple(version("httpx")) >= (0, 29, 0)

    sent: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={"result": ACCOUNT_INFO_RESULT})

    real_client = httpx.AsyncClient

    def client_factory(**kwargs: Any) -> httpx.AsyncClient:
        return real_client(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(json_rpc_base, "AsyncClient", client_factory)

    async def round_trip() -> Any:
        client = AsyncJsonRpcClient(URL)
        return await client.request(AccountInfo(account=ACCOUNT))

    response = asyncio.run(round_trip())

    assert response.is_successful()
    assert response.result["account_data"]["Account"] == ACCOUNT
    assert len(sent) == 1
    request = sent[0]
    assert request.method == "POST"
    assert str(request.url) == URL
    body = json.loads(request.content)
    assert body["method"] == "account_info"
    assert body["params"][0]["account"] == ACCOUNT


# spec: CONN-EMERALD-EXCHANGE-XRPL-R014
@pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R014")
def test_the_faucet_funding_post_runs_on_the_overridden_httpx_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent: list[httpx.Request] = []
    status = 200

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(status, json={"detail": "not funded"})

    real_client = httpx.AsyncClient

    def client_factory(**kwargs: Any) -> httpx.AsyncClient:
        return real_client(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", client_factory)

    async def fund() -> None:
        await wallet_generation._request_funding(URL, ACCOUNT)

    asyncio.run(fund())
    assert len(sent) == 1
    assert json.loads(sent[0].content)["destination"] == ACCOUNT

    status = 500
    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(fund())
