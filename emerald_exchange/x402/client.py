"""The pay-and-retry loop: one request, settle in RLUSD, one retry with the proof."""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from typing import Any

from scion_sdk.payments import (
    BudgetLimits,
    PaymentChallenge,
    PaymentStatus,
    X402PaymentClient,
)

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.x402.models import X402Request
from emerald_exchange.x402.settlement import settle_rlusd
from emerald_exchange.xrpl.session import XrplSession
from emerald_exchange.xrpl.wallet import load_wallet

logger = logging.getLogger(__name__)

#: ``transport(method, url, headers, timeout_s) -> (status, response headers, body text)``
Transport = Callable[
    [str, str, Mapping[str, str], float], tuple[int, Mapping[str, str], str]
]

_TIMEOUT_BOUNDS = (1, 120)


def timeout_seconds() -> float:
    value = float(cfg("x402.timeout_s", 20))
    return min(max(value, _TIMEOUT_BOUNDS[0]), _TIMEOUT_BOUNDS[1])


def governed_transport(
    method: str, url: str, headers: Mapping[str, str], timeout: float
) -> tuple[int, Mapping[str, str], str]:
    """Validate the destination with the SDK source-egress policy, then one request."""
    import httpx
    from scion_sdk.source_connectors.http_safety import require_safe_source_url

    require_safe_source_url(url)
    response = httpx.request(
        method, url, headers=dict(headers), timeout=timeout, follow_redirects=False
    )
    return response.status_code, response.headers, response.text


def _challenge(headers: Mapping[str, str], request: X402Request) -> PaymentChallenge:
    client = X402PaymentClient()
    challenge = client.handle_402(headers, request.resource)
    if not challenge.challenge_id.strip() or not challenge.recipient_address.strip():
        raise Refusal("X402_CHALLENGE_INVALID")
    if challenge.amount <= 0:
        raise Refusal("X402_CHALLENGE_INVALID")
    if challenge.currency.upper() != request.currency.upper():
        raise Refusal("X402_CURRENCY_UNSUPPORTED")
    if challenge.currency.upper() != "RLUSD":
        raise Refusal("X402_CURRENCY_UNSUPPORTED")
    return challenge


def _within_max(challenge: PaymentChallenge, request: X402Request) -> None:
    cap = float(request.max_amount)
    limits = BudgetLimits(
        max_single_payment=cap,
        max_daily_spend=cap,
        max_monthly_spend=cap,
        allowed_currencies=[challenge.currency],
        allowed_chains=[challenge.chain],
        require_approval_above=cap,
    )
    ok, reason = X402PaymentClient(budget_limits=limits).authorize_payment(challenge)
    if not ok:
        raise Refusal("X402_AMOUNT_EXCEEDS_MAX", reason)


def fetch_paid(
    request: X402Request,
    *,
    action: str,
    session: XrplSession,
    wallet_ref: str = "",
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
    transport: Transport = governed_transport,
) -> dict[str, Any]:
    """``preview`` reads the price; ``pay`` settles and retries exactly once.

    ``pay`` with ``execute`` false stops at the settlement plan. Attribution,
    the spending limit and the kill switch run inside the settlement, before
    anything is signed.
    """
    timeout = timeout_seconds()
    status, headers, body = transport(request.method, request.resource, {}, timeout)
    if status != 402:
        return {"paid": False, "status": status, "body": body}
    challenge = _challenge(headers, request)
    price = {
        "challenge_id": challenge.challenge_id,
        "amount": str(challenge.amount),
        "currency": challenge.currency,
        "recipient": challenge.recipient_address,
        "chain": challenge.chain,
    }
    if action == "preview":
        return {"paid": False, "status": 402, "price": price}
    if action != "pay":
        raise Refusal("X402_ACTION_UNKNOWN")
    _within_max(challenge, request)
    settlement = settle_rlusd(
        session, challenge, wallet_ref, execute=execute, confirmation=confirmation
    )
    if not execute and not settlement.get("hash"):
        return {"paid": False, "status": 402, "price": price, "settlement": settlement}
    if not settlement.get("hash") or (
        settlement.get("ledger_result") not in (None, "tesSUCCESS")
    ):
        session.governor.record_failure("x402")
        raise Refusal(
            "X402_SETTLEMENT_FAILED", str(settlement.get("ledger_result", ""))
        )
    address = load_wallet(session.store, wallet_ref).classic_address
    sdk = X402PaymentClient(wallet_address=address)
    proof = sdk.create_proof(challenge, str(settlement["hash"]))
    status, headers, body = transport(
        request.method, request.resource, sdk.get_proof_headers(proof), timeout
    )
    if status == 402:
        session.governor.record_failure("x402")
        sdk.record_payment(
            challenge, proof, PaymentStatus.REJECTED_BY_GUARD, "second 402"
        )
        raise Refusal("X402_PAYMENT_REJECTED", str(headers.get("X-Payment-Error", "")))
    record = sdk.record_payment(challenge, proof)
    return {
        "paid": True,
        "status": status,
        "body": body,
        "price": price,
        "hash": settlement["hash"],
        "already_settled": settlement.get("error") == "X402_ALREADY_SETTLED",
        "payment_id": record.payment_id,
    }
