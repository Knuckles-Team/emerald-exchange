"""Trust lines: set, raise, remove and read."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from emerald_exchange._cfg import Refusal
from emerald_exchange.payments.governor import decimal_amount
from emerald_exchange.xrpl.account import account_lines
from emerald_exchange.xrpl.apply import apply_transaction
from emerald_exchange.xrpl.session import XrplSession
from emerald_exchange.xrpl.wallet import load_wallet


def _tx(issuer: str, currency: str, limit: str) -> dict[str, Any]:
    return {
        "TransactionType": "TrustSet",
        "LimitAmount": {"currency": currency, "issuer": issuer, "value": limit},
    }


def _line(
    session: XrplSession, wallet_ref: str, issuer: str, currency: str
) -> dict[str, Any] | None:
    address = load_wallet(session.store, wallet_ref).classic_address
    for line in account_lines(session.client(), address, peer=issuer).get("lines", []):
        if line.get("currency") == currency:
            return dict(line)
    return None


def trust_set(
    session: XrplSession,
    issuer: str,
    currency: str,
    limit: str,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Create the line with a limit (a trust-line limit is not a spend)."""
    value = decimal_amount(limit)
    return apply_transaction(
        session,
        _tx(issuer, currency, format(value, "f")),
        wallet_ref,
        request_id,
        execute=execute,
        confirmation=confirmation,
    )


def trust_raise(
    session: XrplSession,
    issuer: str,
    currency: str,
    limit: str,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Increase the limit of an existing line; a limit that is not higher is refused."""
    value = decimal_amount(limit)
    line = _line(session, wallet_ref, issuer, currency)
    if line is None or value <= Decimal(str(line.get("limit", "0"))):
        raise Refusal("TRUSTLINE_LIMIT_NOT_HIGHER")
    return apply_transaction(
        session,
        _tx(issuer, currency, format(value, "f")),
        wallet_ref,
        request_id,
        execute=execute,
        confirmation=confirmation,
    )


def trust_remove(
    session: XrplSession,
    issuer: str,
    currency: str,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Set the limit to 0; a line that still holds a balance is refused."""
    line = _line(session, wallet_ref, issuer, currency)
    if line is not None and Decimal(str(line.get("balance", "0"))) != 0:
        raise Refusal("TRUSTLINE_BALANCE_NONZERO")
    return apply_transaction(
        session,
        _tx(issuer, currency, "0"),
        wallet_ref,
        request_id,
        execute=execute,
        confirmation=confirmation,
    )


def trust_get(session: XrplSession, address: str, issuer: str = "") -> dict[str, Any]:
    """Limit and balance per issuer and currency for one account."""
    result = account_lines(session.client(), address, peer=issuer)
    return {
        "account": address,
        "lines": [
            {
                "issuer": line.get("account"),
                "currency": line.get("currency"),
                "limit": line.get("limit"),
                "balance": line.get("balance"),
            }
            for line in result.get("lines", [])
        ],
    }
