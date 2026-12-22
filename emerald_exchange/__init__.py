"""Emerald Exchange — Unified Finance MCP Server.

CONCEPT:AU-AHE.assimilation.autonomous-trading-ecosystem — Emerald Exchange Core

Provides fully abstracted exchange backends for equities, crypto, and
derivatives trading. All functionality is tool-driven via MCP.
"""

from scion_sdk.connector import Connector
from scion_sdk.connector_identity import connector_version

from emerald_exchange.mcp_server import register_trading_surface

__version__ = connector_version("emerald_exchange")


# The one declared connector identity: the fleet name (SDK-CONNECTOR-CONTROL-R071).
# The start command serves this declaration, so both name the same tools.
connector = Connector(
    extra_registrations=(register_trading_surface,),
    instructions="Unified Finance MCP — Exchange backends, risk management, and trading tools",
)

__all__ = ["__version__", "connector"]
