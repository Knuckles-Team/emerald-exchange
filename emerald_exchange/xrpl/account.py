"""Account and portfolio reads; results come from the ledger unchanged."""

from __future__ import annotations

from typing import Any

from emerald_exchange.xrpl.client import XrplClient


def account_info(client: XrplClient, address: str) -> dict[str, Any]:
    """``account_info`` for one address; an absent account is ``ACCOUNT_NOT_FOUND``."""
    return client.request("account_info", account=address, ledger_index="validated")


def account_lines(client: XrplClient, address: str, peer: str = "") -> dict[str, Any]:
    """Trust lines of one address, optionally against one issuer."""
    params: dict[str, Any] = {"account": address, "ledger_index": "validated"}
    if peer:
        params["peer"] = peer
    return client.request("account_lines", **params)


def account_offers(client: XrplClient, address: str) -> dict[str, Any]:
    """Open DEX offers of one address."""
    return client.request("account_offers", account=address, ledger_index="validated")


def account_objects(
    client: XrplClient, address: str, object_type: str = ""
) -> dict[str, Any]:
    """Ledger objects owned by one address, optionally of one type."""
    params: dict[str, Any] = {"account": address, "ledger_index": "validated"}
    if object_type:
        params["type"] = object_type
    return client.request("account_objects", **params)
