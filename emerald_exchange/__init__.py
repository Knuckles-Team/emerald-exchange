"""Emerald Exchange — Unified Finance MCP Server.

CONCEPT:AU-AHE.assimilation.autonomous-trading-ecosystem — Emerald Exchange Core

Provides fully abstracted exchange backends for equities, crypto, and
derivatives trading. All functionality is tool-driven via MCP.
"""

from scion_sdk.connector import Connector
from scion_sdk.connector_identity import connector_version

from emerald_exchange.exchange_operations import ExchangeReadOperations

__version__ = connector_version("emerald_exchange")


def _get_client():
    """Per-call read-only exchange operations over the configured backend."""
    from emerald_exchange.serving import read_operations

    return read_operations()


def _register(context):
    """Add the trading domains to the served connector (one assembly)."""
    from emerald_exchange.serving import register_domains

    register_domains(context)


# The one declared connector identity: the fleet name (SDK-CONNECTOR-CONTROL-R071).
# The SDK serves the read-only exchange operations as per-operation tools under
# the fleet name, so the connector sources declaration matches the served tools.
connector = Connector(
    api=ExchangeReadOperations,
    get_client=_get_client,
    instructions="Unified Finance MCP — Exchange backends, risk management, and trading tools",
    extra_registrations=(_register,),
)

__all__ = ["__version__", "connector"]
