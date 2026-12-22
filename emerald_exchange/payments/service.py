"""The payments domain: one governed path for every rail."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from typing import Any

from scion_sdk.payments import PaymentChallenge, X402PaymentClient

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.live_gate import LIVE_CLOSED
from emerald_exchange.payments.governor import (
    PaymentGovernor,
    configured_limits,
    decimal_amount,
)
from emerald_exchange.payments.rails import PaperRail, PaymentRail


def plan_digest(rail: str, to: str, amount: str, currency: str, request_id: str) -> str:
    """Digest of one send plan; an approval confirms exactly this value."""
    body = json.dumps([rail, to, amount, currency, request_id], separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()


class PaymentService:
    """Admit through the governor, then send on the named rail (or simulate)."""

    def __init__(
        self,
        governor: PaymentGovernor,
        rails: Mapping[str, PaymentRail],
        paper: PaperRail | None = None,
    ) -> None:
        self.governor = governor
        self._rails = dict(rails)
        self._paper = paper or PaperRail()
        self._payments: dict[str, dict[str, Any]] = {}
        self._pending: dict[str, dict[str, Any]] = {}

    def rail(self, name: str) -> PaymentRail:
        try:
            return self._rails[name]
        except KeyError:
            raise Refusal("PAYMENTS_RAIL_UNKNOWN", name) from None

    def send(
        self,
        rail: str,
        to: str,
        amount: str,
        currency: str,
        request_id: str,
        *,
        live: bool = False,
        approved: bool = False,
    ) -> dict[str, Any]:
        """Send on a paper rail. ``approved`` states that a person confirmed it."""
        self.rail(rail)  # an unknown rail refuses first
        decimal_amount(amount)
        digest = plan_digest(rail, to, amount, currency, request_id)
        if live:
            raise Refusal(LIVE_CLOSED)
        target: PaymentRail = self._paper
        try:
            admission = self.governor.admit(
                amount,
                currency,
                rail,
                request_id,
                trailing_24h=target.spent_24h(currency),
                approved=approved,
            )
        except Refusal as exc:
            if exc.code == "APPROVAL_REQUIRED":
                self._pending[digest] = {
                    "plan_digest": digest,
                    "rail": rail,
                    "to": to,
                    "amount": amount,
                    "currency": currency,
                    "request_id": request_id,
                }
                raise Refusal("APPROVAL_REQUIRED", digest) from None
            raise
        try:
            receipt = target.send(to, amount, currency, request_id)
        except Exception:
            self.governor.record_failure(rail)
            raise
        self.governor.record_success(rail)
        self._pending.pop(digest, None)
        sender = str(receipt.get("sender", ""))
        sdk = X402PaymentClient(wallet_address=sender)
        challenge = PaymentChallenge(
            resource_url=f"payments://{rail}",
            amount=float(amount),
            currency=currency,
            recipient_address=to,
            chain=rail,
            challenge_id=request_id,
        )
        proof = sdk.create_proof(
            challenge, str(receipt.get("hash") or receipt.get("reference"))
        )
        record = sdk.record_payment(challenge, proof)
        result = {
            **admission,
            "payment_id": f"{rail}:{record.payment_id}:{request_id}",
            "rail": rail,
            "simulated": True,
            "receipt": receipt,
        }
        self._payments[result["payment_id"]] = result
        return result

    def get_balance(
        self, rail: str, currency: str, *, live: bool = False
    ) -> dict[str, Any]:
        named = self.rail(rail)
        return (named if live else self._paper).balance(currency)

    def get_spend_limits(self, currency: str) -> dict[str, Any]:
        limits = configured_limits(currency)
        threshold = cfg("payments.approve_above", "")
        return {
            "currency": currency,
            "per_tx": str(limits.per_tx) if limits else None,
            "daily": str(limits.daily) if limits else None,
            "approve_above": str(threshold) if threshold != "" else None,
            "mode": self.governor.mode(),
            "stage": self.governor.stage(),
            "halted": self.governor.halted,
            "breaker_open": self.governor.breaker_open,
        }

    def get_payment(self, payment_id: str) -> dict[str, Any]:
        try:
            return self._payments[payment_id]
        except KeyError:
            raise Refusal("PAYMENT_NOT_FOUND") from None

    def list_payments(self, limit: int = 50) -> list[dict[str, Any]]:
        return list(self._payments.values())[-max(limit, 0) :]

    def list_pending_approvals(self) -> list[dict[str, Any]]:
        return list(self._pending.values())

    def halt(self, reason: str) -> dict[str, Any]:
        return self.governor.halt(reason)
