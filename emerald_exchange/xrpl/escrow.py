"""Escrow-gated work: XRP escrows locked by a crypto-condition."""

from __future__ import annotations

import hashlib
import secrets
import time
from collections.abc import Mapping
from typing import Any

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.xrpl.account import account_objects
from emerald_exchange.xrpl.apply import apply_transaction, decimal_to_drops
from emerald_exchange.xrpl.attribution import RIPPLE_EPOCH
from emerald_exchange.xrpl.session import XrplSession

_TIMEOUT_BOUNDS = (3600, 2592000)
_TIMEOUT_DEFAULT = 86400
WORK_ORDER_MEMO = "work-order"


def condition_for(preimage: bytes) -> str:
    """The PREIMAGE-SHA-256 crypto-condition (hex) of a preimage."""
    digest = hashlib.sha256(preimage).hexdigest().upper()
    return f"A0258020{digest}8101{len(preimage):02X}"


def fulfillment_for(preimage: bytes) -> str:
    """The matching fulfillment (hex)."""
    n = len(preimage)
    return f"A0{n + 2:02X}80{n:02X}{preimage.hex().upper()}"


def timeout_seconds() -> int:
    value = int(cfg("xrpl.escrow.timeout_s", _TIMEOUT_DEFAULT))
    return min(max(value, _TIMEOUT_BOUNDS[0]), _TIMEOUT_BOUNDS[1])


def _ripple_now() -> int:
    return int(time.time()) - RIPPLE_EPOCH


def escrow_create(
    session: XrplSession,
    destination: str,
    amount: str,
    work_order_id: str,
    wallet_ref: str,
    request_id: str,
    *,
    currency: str = "XRP",
    fulfillment: str = "",
    cancel_after: int = 0,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Lock XRP against a work order. Preview returns ``replay`` values to pass back."""
    if currency != "XRP":
        raise Refusal("ESCROW_ASSET_UNSUPPORTED")
    drops = decimal_to_drops(amount)
    preimage = (
        bytes.fromhex(fulfillment)[4:] if fulfillment else secrets.token_bytes(32)
    )
    deadline = cancel_after or _ripple_now() + timeout_seconds()
    tx = {
        "TransactionType": "EscrowCreate",
        "Destination": destination,
        "Amount": str(drops),
        "Condition": condition_for(preimage),
        "CancelAfter": deadline,
        "Memos": [
            {
                "Memo": {
                    "MemoType": WORK_ORDER_MEMO.encode().hex().upper(),
                    "MemoData": work_order_id.encode().hex().upper(),
                }
            }
        ],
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
        extra_preview={
            "work_order_id": work_order_id,
            "replay": {
                "fulfillment": fulfillment_for(preimage),
                "cancel_after": deadline,
            },
        },
    )


def _find(session: XrplSession, owner: str, condition: str) -> dict[str, Any]:
    objects = account_objects(session.client(), owner, "escrow").get(
        "account_objects", []
    )
    for item in objects:
        if item.get("Condition") == condition:
            return dict(item)
    raise Refusal("ESCROW_NOT_FOUND")


def escrow_status(session: XrplSession, owner: str, condition: str) -> dict[str, Any]:
    """The escrow object with its cancel-after time and whether it is cancelable now."""
    item = _find(session, owner, condition)
    now = _ledger_time(session)
    after = item.get("CancelAfter")
    return {
        "escrow": item,
        "cancel_available_at": after,
        "cancelable": after is not None and now >= int(after),
    }


def _ledger_time(session: XrplSession) -> int:
    ledger = session.client().request("ledger", ledger_index="validated")
    return int(ledger["ledger"]["close_time"])


def escrow_release(
    session: XrplSession,
    owner: str,
    offer_sequence: int,
    condition: str,
    fulfillment: str,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Release on acceptance: EscrowFinish with the fulfillment."""
    _find(session, owner, condition)
    tx = {
        "TransactionType": "EscrowFinish",
        "Owner": owner,
        "OfferSequence": offer_sequence,
        "Condition": condition,
        "Fulfillment": fulfillment,
    }
    return apply_transaction(
        session, tx, wallet_ref, request_id, execute=execute, confirmation=confirmation
    )


def escrow_refuse(
    session: XrplSession,
    owner: str,
    offer_sequence: int,
    condition: str,
    wallet_ref: str,
    request_id: str,
    *,
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Record the refusal and report when the escrow can be cancelled.

    Before ``CancelAfter`` the preview reports ``cancel_available_at`` and an
    execute is refused with ``ESCROW_NOT_YET_CANCELABLE``. At or after it,
    ``EscrowCancel`` runs like any mutating call.
    """
    status = escrow_status(session, owner, condition)
    if not status["cancelable"]:
        if execute:
            raise Refusal("ESCROW_NOT_YET_CANCELABLE")
        return {
            "executed": False,
            "refusal_recorded": True,
            "cancelable": False,
            "cancel_available_at": status["cancel_available_at"],
        }
    tx = {
        "TransactionType": "EscrowCancel",
        "Owner": owner,
        "OfferSequence": offer_sequence,
    }
    out = apply_transaction(
        session, tx, wallet_ref, request_id, execute=execute, confirmation=confirmation
    )
    return {
        **out,
        "refusal_recorded": True,
        "cancelable": True,
        "cancel_available_at": status["cancel_available_at"],
    }
