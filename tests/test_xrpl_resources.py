"""The four xrpl:// resources: packaged docs and endpoints, TTL-cached live reads."""

from __future__ import annotations

import asyncio
import json

import pytest
from fastmcp import Client, FastMCP

from emerald_exchange._cfg import Refusal
from emerald_exchange.xrpl.client import XrplClient
from emerald_exchange.xrpl.resources import LiveResources, register_resources
from tests.xrpl_support import Ledger

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R010")

INFO = {
    "info": {
        "server_state": "full",
        "complete_ledgers": "1-9",
        "network_id": 1,
        "load_factor": 1,
        "validated_ledger": {
            "seq": 9,
            "base_fee_xrp": 1e-05,
            "reserve_base_xrp": 1,
            "reserve_inc_xrp": 0.2,
        },
    }
}


def _read(server, uri):
    async def go():
        async with Client(server) as client:
            return (await client.read_resource(uri))[0].text

    return asyncio.run(go())


def test_docs_endpoints_fees_status_resources(monkeypatch):
    node = Ledger(server_info=INFO)
    now = [0.0]
    live = LiveResources(lambda: XrplClient("testnet", "x", node), lambda: now[0])
    server = FastMCP("t")
    register_resources(server, live)

    async def listing():
        async with Client(server) as client:
            return (
                {str(r.uri) for r in await client.list_resources()},
                {t.uriTemplate for t in await client.list_resource_templates()},
            )

    listed, templates = asyncio.run(listing())
    assert (
        "xrpl://{name}" in templates
    )  # docs, endpoints, fees and status resolve from it
    assert not [
        u for u in listed if u.startswith("xrpl://")
    ]  # no live entry in resources/list
    assert json.loads(_read(server, "xrpl://nothing")) == {
        "error": "XRPL_RESOURCE_UNKNOWN"
    }
    assert "plan_digest" in _read(server, "xrpl://docs")
    assert json.loads(_read(server, "xrpl://endpoints"))["default_network"] == "testnet"

    fees = json.loads(_read(server, "xrpl://fees"))
    assert fees["reserve_base_xrp"] == 1 and fees["base_fee_xrp"] == 1e-05
    status = json.loads(_read(server, "xrpl://status"))
    assert status["server_state"] == "full" and status["validated_ledger"] == 9
    assert node.methods().count("server_info") == 1  # cached within the TTL

    now[0] = 100.0  # older than the default 30 seconds
    _read(server, "xrpl://status")
    assert node.methods().count("server_info") == 2
    monkeypatch.setenv("XRPL_RESOURCES_TTL_S", "1")  # bounded up to 5 seconds
    now[0] = 103.0
    _read(server, "xrpl://fees")
    assert node.methods().count("server_info") == 2
    now[0] = 106.0
    _read(server, "xrpl://fees")
    assert node.methods().count("server_info") == 3


def test_unreachable_live_entry():
    def unreachable():
        raise Refusal("XRPL_UNREACHABLE")

    server = FastMCP("t")
    register_resources(server, LiveResources(unreachable))
    assert json.loads(_read(server, "xrpl://fees")) == {"error": "XRPL_UNREACHABLE"}
    assert json.loads(_read(server, "xrpl://status")) == {"error": "XRPL_UNREACHABLE"}
    assert "testnet" in _read(server, "xrpl://endpoints")  # packaged files still serve
