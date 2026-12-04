"""RLUSD settlement of an x402 challenge through the XRPL payment path."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from scion_sdk.payments import PaymentChallenge

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.xrpl import attribution
from emerald_exchange.xrpl.payments import send_rlusd
from emerald_exchange.xrpl.session import XrplSession
from emerald_exchange.xrpl.wallet import load_wallet


def settled_hash(session: XrplSession, address: str, challenge_id: str) -> str | None:
    """The hash of a payment already attributed to ``challenge_id``, if any."""
    agent = str(cfg("xrpl.agent_id", ""))
    for entry in attribution.audit_trail(session.client(), address):
        if entry["request"] == challenge_id and (not agent or entry["agent"] == agent):
            return str(entry["hash"])
    return None


def settle_rlusd(
    session: XrplSession,
    challenge: PaymentChallenge,
    wallet_ref: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Pay ``challenge`` in RLUSD, or report that it was already paid.

    The memo of the payment carries the challenge id; a match in the trail
    returns the existing hash with ``X402_ALREADY_SETTLED`` and sends nothing.
    """
    address = load_wallet(session.store, wallet_ref).classic_address
    existing = settled_hash(session, address, challenge.challenge_id)
    if existing:
        return {"settled": True, "error": "X402_ALREADY_SETTLED", "hash": existing}
    try:
        result = send_rlusd(
            session,
            challenge.recipient_address,
            format(Decimal(str(challenge.amount)), "f"),
            wallet_ref,
            challenge.challenge_id,
            execute=execute,
            confirmation=confirmation,
        )
    except Refusal as exc:
        if exc.code == "TRUSTLINE_MISSING":
            raise Refusal("X402_TRUSTLINE_MISSING") from None
        raise
    return {"settled": bool(result.get("executed")), **result}
