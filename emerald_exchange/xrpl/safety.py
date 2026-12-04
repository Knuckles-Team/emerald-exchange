"""Safety defaults: testnet unless a plan amendment opens production."""

from __future__ import annotations

from emerald_exchange._cfg import Refusal

#: Row IDs that open mainnet. Empty today; a plan amendment adds an ID with its
#: row. Fixed, never auto-tuned.
PRODUCTION_OPTIN_ROWS: tuple[str, ...] = ()

DEFAULT_NETWORK = "testnet"
NETWORKS = ("testnet", "devnet", "mainnet")


def require_network(network: str, optin_row: str = "") -> str:
    """Return ``network`` if it may be connected, else refuse.

    Raises:
        Refusal: ``PRODUCTION_NOT_ENABLED`` for mainnet without a listed opt-in
            row; ``XRPL_NETWORK_UNKNOWN`` for any other unknown name.
    """
    if network not in NETWORKS:
        raise Refusal("XRPL_NETWORK_UNKNOWN")
    if network == "mainnet" and optin_row not in PRODUCTION_OPTIN_ROWS:
        raise Refusal("PRODUCTION_NOT_ENABLED")
    return network
