"""Emerald Exchange MCP server: the console script serves the packaged connector.

The one assembly is ``emerald_exchange.serving`` through the SDK's ``build_server``; this
entry point only runs it.
"""

from scion_sdk.connector import run


def mcp_server() -> None:
    """Console-script entry point: build the connector's server and run the selected transport."""
    run("emerald_exchange")


if __name__ == "__main__":
    mcp_server()
