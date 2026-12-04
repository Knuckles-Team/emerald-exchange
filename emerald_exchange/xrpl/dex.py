"""Native DEX and AMM operations: offers, order book reads and swaps."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from emerald_exchange._cfg import Refusal
from emerald_exchange.xrpl.account import account_offers
from emerald_exchange.xrpl.apply import apply_transaction
from emerald_exchange.xrpl.session import XrplSession
from emerald_exchange.xrpl.wallet import load_wallet

Amount = str | dict[str, str]


def _spend(amount: Amount) -> tuple[str, str]:
    """(decimal amount, currency) of an XRPL amount, for the spend check."""
    if isinstance(amount, dict):
        return str(amount["value"]), "RLUSD" if amount.get("currency", "").startswith(
            "524C5553"
        ) else str(amount["currency"])
    return str(int(amount) / 1_000_000), "XRP"


def price_impact(quantity: float, market: Mapping[str, float] | None) -> dict[str, Any]:
    """Price impact from medulla (``finance.market_impact``); emerald holds no formula.

    Without the engine only this field reports ``engine_unavailable``.
    """
    from scion_sdk.compute import ComputeUnavailableError

    from emerald_exchange._engine import require_compute

    if not market:
        return {"error": "impact_inputs_missing"}
    try:
        value = require_compute().call(
            "finance.market_impact",
            daily_volatility=float(market["daily_volatility"]),
            order_quantity=quantity,
            average_daily_volume=float(market["average_daily_volume"]),
        )
    except ComputeUnavailableError:
        return {"error": "engine_unavailable"}
    return {"impact": value}


def offer_create(
    session: XrplSession,
    taker_pays: Amount,
    taker_gets: Amount,
    wallet_ref: str,
    request_id: str,
    *,
    market: Mapping[str, float] | None = None,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Place a DEX offer; the amount given up is the spend that is checked."""
    amount, currency = _spend(taker_gets)
    tx = {
        "TransactionType": "OfferCreate",
        "TakerPays": taker_pays,
        "TakerGets": taker_gets,
    }
    return apply_transaction(
        session,
        tx,
        wallet_ref,
        request_id,
        amount=amount,
        currency=currency,
        execute=execute,
        confirmation=confirmation,
        extra_preview={"price_impact": price_impact(float(amount), market)},
    )


def offer_cancel(
    session: XrplSession,
    offer_sequence: int,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Cancel one open offer; an unknown sequence is ``OFFER_NOT_FOUND``."""
    address = load_wallet(session.store, wallet_ref).classic_address
    offers = account_offers(session.client(), address).get("offers", [])
    if not any(int(o.get("seq", -1)) == offer_sequence for o in offers):
        raise Refusal("OFFER_NOT_FOUND")
    tx = {"TransactionType": "OfferCancel", "OfferSequence": offer_sequence}
    return apply_transaction(
        session, tx, wallet_ref, request_id, execute=execute, confirmation=confirmation
    )


def book_offers(
    session: XrplSession, taker_gets: Amount, taker_pays: Amount, limit: int = 20
) -> dict[str, Any]:
    """Order-book offers for one pair, unchanged from the ledger."""
    return session.client().request(
        "book_offers",
        taker_gets=_book_side(taker_gets),
        taker_pays=_book_side(taker_pays),
        limit=limit,
    )


def _book_side(side: Amount) -> dict[str, str]:
    if isinstance(side, dict):
        return {"currency": side["currency"], "issuer": side["issuer"]}
    return {"currency": "XRP"}


def amm_swap(
    session: XrplSession,
    deliver: Amount,
    send_max: Amount,
    wallet_ref: str,
    request_id: str,
    *,
    market: Mapping[str, float] | None = None,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Swap through the ledger's paths: a Payment to self with SendMax and Paths."""
    address = load_wallet(session.store, wallet_ref).classic_address
    found = session.client().request(
        "ripple_path_find",
        source_account=address,
        destination_account=address,
        destination_amount=deliver,
        send_max=send_max,
    )
    alternatives = found.get("alternatives") or []
    if not alternatives:
        raise Refusal("NO_PATH")
    amount, currency = _spend(send_max)
    tx = {
        "TransactionType": "Payment",
        "Destination": address,
        "Amount": deliver,
        "SendMax": send_max,
        "Paths": alternatives[0]["paths_computed"],
        "Flags": 131072,
    }
    return apply_transaction(
        session,
        tx,
        wallet_ref,
        request_id,
        amount=amount,
        currency=currency,
        execute=execute,
        confirmation=confirmation,
        extra_preview={"price_impact": price_impact(float(amount), market)},
    )
