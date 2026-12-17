"""The payments domain: one governed path for every rail."""

from __future__ import annotations

import hashlib
import json
import time
from collections.abc import Callable, Mapping
from typing import Any

from scion_sdk.payments import PaymentChallenge, X402PaymentClient

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.payments.governor import (
    LIVE_STAGE,
    PaymentGovernor,
    configured_limits,
    decimal_amount,
)
from emerald_exchange.payments.rails import PaperRail, PaymentRail
from emerald_exchange.payments.wallet import WalletProvider, select_provider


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
        wallet: Callable[[], WalletProvider] | None = None,
    ) -> None:
        self.governor = governor
        self._rails = dict(rails)
        self._paper = paper or PaperRail()
        self._wallet = wallet or select_provider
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
        confirmation: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        named = self.rail(rail)
        decimal_amount(amount)
        digest = plan_digest(rail, to, amount, currency, request_id)
        if live:
            named.require_extra()
            if (
                not bool(cfg("payments.live_opt_in", False))
                or self.governor.mode() != "live"
                or self.governor.stage() != LIVE_STAGE
            ):
                raise Refusal("PAYMENTS_LIVE_NOT_ENABLED")
        target: PaymentRail = named if live else self._paper
        approved = bool(confirmation) and confirmation.get("plan_digest") == digest
        try:
            admission = self.governor.admit(
                amount,
                currency,
                rail,
                request_id,
                trailing_24h=target.spent_24h(currency),
                live=live,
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
        provider = self._wallet() if live else None
        try:
            receipt = target.send(to, amount, currency, request_id, confirmation)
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
            "simulated": not live,
            "receipt": receipt,
            "wallet": provider.name if provider else None,
            "at_ms": int(time.time() * 1000),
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

    def list_ledger(self, limit: int = 50) -> dict[str, Any]:
        """The recorded payments as ledger entries, newest first: ``entries`` and ``next_cursor``.

        Only a settled send is recorded, so every entry is a settled debit; a refusal is returned to
        its caller and never stored.
        """
        newest = sorted(
            self._payments.values(), key=lambda r: (-r["at_ms"], r["payment_id"])
        )
        entries = [
            {
                "entry_id": record["payment_id"],
                "direction": "debit",
                "amount": record["amount"],
                "currency": record["currency"],
                "status": "settled",
                "refusal_code": None,
                "at_ms": record["at_ms"],
            }
            for record in newest[: max(limit, 0)]
        ]
        return {"entries": entries, "next_cursor": None}

    def list_pending_approvals(self) -> list[dict[str, Any]]:
        return list(self._pending.values())

    def halt(self, reason: str) -> dict[str, Any]:
        self.governor.halt(reason)
        return {"halted": True, "reason": reason}
