"""Spending limits and the kill switch for XRPL value: a client of the governor."""

from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal
from typing import Any

from emerald_exchange._cfg import cfg
from emerald_exchange.payments.governor import Limits, PaymentGovernor
from emerald_exchange.xrpl import attribution
from emerald_exchange.xrpl.client import XrplClient

#: RLUSD as an XRPL issued-currency code (hex form of ``RLUSD``).
RLUSD_CURRENCY = "524C555344000000000000000000000000000000"

#: Operator-set Fixed defaults of ``xrpl.limits.*``, each bounded to [0, 10000].
_DEFAULTS = {
    "per_tx_xrp": 10,
    "daily_xrp": 50,
    "per_tx_rlusd": 10,
    "daily_rlusd": 50,
}
_BOUND = (Decimal(0), Decimal(10000))


def _bounded(key: str) -> Decimal:
    value = Decimal(str(cfg(f"xrpl.limits.{key}", _DEFAULTS[key])))
    return min(max(value, _BOUND[0]), _BOUND[1])


def xrpl_limits(currency: str) -> Limits | None:
    """The configured limits of one XRPL currency (``XRP`` or ``RLUSD``)."""
    key = currency.lower()
    if f"per_tx_{key}" not in _DEFAULTS:
        return None
    return Limits(_bounded(f"per_tx_{key}"), _bounded(f"daily_{key}"))


def xrpl_governor(risk_guard: Any) -> PaymentGovernor:
    """The governor XRPL operations use: XRPL limits and the attribution check."""
    return PaymentGovernor(
        risk_guard, limits=xrpl_limits, attribution=attribution.require_configured
    )


def trailing_24h(client: XrplClient, address: str, currency: str) -> Decimal:
    """Value sent in the trailing 24 hours, read from the ledger trail."""
    total = Decimal(0)
    for entry in attribution.audit_trail(client, address):
        if entry.get("type") != "Payment" or not attribution.within_24h(entry):
            continue
        amount = entry.get("amount")
        if currency == "XRP" and isinstance(amount, str):
            total += Decimal(amount) / Decimal(1_000_000)
        elif (
            isinstance(amount, dict)
            and amount.get("currency") in (currency, RLUSD_CURRENCY)
            and currency == "RLUSD"
        ):
            total += Decimal(str(amount["value"]))
    return total


def check_spend(
    amount: Any,
    currency: str,
    *,
    governor: PaymentGovernor,
    client: XrplClient | None = None,
    address: str = "",
    request_id: str = "check",
    trail: Callable[[str], Decimal] | None = None,
    approved: bool = False,
) -> dict[str, Any]:
    """Admit ``amount`` of ``currency`` or raise ``SPEND_LIMIT_EXCEEDED`` or
    ``KILL_SWITCH_ACTIVE``. The trailing total comes from the ledger trail."""
    if trail is not None:
        spent = trail(currency)
    elif client is not None and address:
        spent = trailing_24h(client, address, currency)
    else:
        spent = Decimal(0)
    return governor.admit(
        amount,
        currency,
        "xrpl",
        request_id,
        trailing_24h=spent,
        live=client is not None and client.network == "mainnet",
        approved=approved,
    )
