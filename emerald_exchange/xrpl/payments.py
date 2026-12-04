"""XRP and RLUSD payments: build, spend-check, attribute, preview, apply."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.payments.governor import decimal_amount
from emerald_exchange.xrpl.account import account_lines
from emerald_exchange.xrpl.apply import apply_transaction, decimal_to_drops
from emerald_exchange.xrpl.risk import RLUSD_CURRENCY
from emerald_exchange.xrpl.session import XrplSession


def rlusd_issuer(network: str) -> str:
    """The configured RLUSD issuer for ``network``; there is no default."""
    issuer = str(cfg(f"xrpl.rlusd.issuer.{network}", "") or "")
    if not issuer:
        raise Refusal("XRPL_ISSUER_UNSET")
    return issuer


def has_trust_line(client: Any, address: str, issuer: str, currency: str) -> bool:
    """Whether ``address`` holds a trust line to ``issuer`` for ``currency``."""
    lines = account_lines(client, address, peer=issuer).get("lines", [])
    return any(line.get("currency") == currency for line in lines)


def send_xrp(
    session: XrplSession,
    destination: str,
    amount: str,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Preview or send XRP; ``amount`` is a decimal XRP string."""
    drops = decimal_to_drops(amount)
    tx = {
        "TransactionType": "Payment",
        "Destination": destination,
        "Amount": str(drops),
    }
    return apply_transaction(
        session,
        tx,
        wallet_ref,
        request_id,
        amount=amount,
        currency="XRP",
        execute=execute,
        confirmation=confirmation,
    )


def send_rlusd(
    session: XrplSession,
    destination: str,
    amount: str,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Preview or send RLUSD; the destination must hold the issuer trust line."""
    client = session.client()
    issuer = rlusd_issuer(client.network)
    value = decimal_amount(amount)
    if not has_trust_line(client, destination, issuer, RLUSD_CURRENCY):
        raise Refusal("TRUSTLINE_MISSING")
    tx = {
        "TransactionType": "Payment",
        "Destination": destination,
        "Amount": {
            "currency": RLUSD_CURRENCY,
            "issuer": issuer,
            "value": format(value, "f"),
        },
    }
    return apply_transaction(
        session,
        tx,
        wallet_ref,
        request_id,
        amount=amount,
        currency="RLUSD",
        execute=execute,
        confirmation=confirmation,
    )
