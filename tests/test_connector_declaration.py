"""The connector declares only what it serves (CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016)."""

from __future__ import annotations

import asyncio

import pytest
from scion_sdk.manifest.connector_declaration import declaration_problems

from emerald_exchange.connector_declaration import DECLARATION

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R016")


def test_the_declaration_names_only_what_the_connector_serves() -> None:
    """The served surface is the console script's server: it registers the order and strategy tools."""
    from tests.served_support import served_mcp

    mcp = served_mcp()
    tools = asyncio.run(mcp.local_provider.list_tools())
    served = {t.name: sorted(t.parameters.get("properties", {})) for t in tools}
    assert declaration_problems(DECLARATION, served) == ()
