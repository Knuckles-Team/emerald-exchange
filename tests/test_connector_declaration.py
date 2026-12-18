"""The connector declares only what it serves (CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016)."""

from __future__ import annotations

import asyncio
import sys

import pytest
from scion_sdk.manifest.connector_declaration import declaration_problems

from emerald_exchange.connector_declaration import DECLARATION

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016")


def test_the_declaration_names_only_what_the_connector_serves() -> None:
    """The served surface is the console script's server: it registers the order and strategy tools."""
    from emerald_exchange.mcp_server import get_mcp_instance

    argv = sys.argv
    sys.argv = [argv[0], "--transport", "stdio"]
    try:
        mcp = get_mcp_instance()[0]
    finally:
        sys.argv = argv
    tools = asyncio.run(mcp.local_provider.list_tools())
    served = {t.name: sorted(t.parameters.get("properties", {})) for t in tools}
    assert declaration_problems(DECLARATION, served) == ()


def test_the_declaration_names_only_what_the_sdk_built_server_serves() -> None:
    """The server the SDK builds from the connector entry point serves the declared tools."""
    from scion_sdk.connector._serve import build_server

    _, mcp = build_server("emerald_exchange", command_args=[])
    tools = asyncio.run(mcp.list_tools())
    items = tools.values() if isinstance(tools, dict) else tools
    served = {t.name: sorted((t.parameters or {}).get("properties", {})) for t in items}
    assert declaration_problems(DECLARATION, served) == ()
    assert not [
        c
        for c in DECLARATION.capabilities
        if getattr(c, "tool", "") == "emerald_orders_submit"
    ]
