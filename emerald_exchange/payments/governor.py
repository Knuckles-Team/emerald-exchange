"""The one payment governor: kill switch, stage, limits, approval, breaker.

It composes the existing hardening and owns no second control set: the kill
switch is :class:`~emerald_exchange.risk_guards.RiskGuard`'s halt, the stage is
the execution policy, and attribution is checked by a caller-supplied hook. The
trailing-24-hour total is supplied by the caller from the audit trail, so a
restart loses nothing.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

from emerald_exchange._cfg import Refusal, cfg

logger = logging.getLogger(__name__)

LIVE_STAGE = "bounded_autonomous"


@dataclass(frozen=True)
class Limits:
    """Per-transaction and trailing-24-hour caps for one currency."""

    per_tx: Decimal
    daily: Decimal


def decimal_amount(value: Any) -> Decimal:
    """A positive, finite decimal amount from a decimal string."""
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise Refusal("AMOUNT_INVALID") from None
    if not amount.is_finite() or amount <= 0:
        raise Refusal("AMOUNT_INVALID")
    return amount


def configured_limits(currency: str) -> Limits | None:
    """Limits from ``payments.limits.per_tx_<cur>`` and ``..daily_<cur>``; unset is ``None``."""
    key = currency.lower()
    per_tx = cfg(f"payments.limits.per_tx_{key}", "")
    daily = cfg(f"payments.limits.daily_{key}", "")
    if per_tx == "" or daily == "":
        return None
    return Limits(Decimal(str(per_tx)), Decimal(str(daily)))


class PaymentGovernor:
    """Admit or refuse one outbound value before it is signed."""

    def __init__(
        self,
        risk_guard: Any,
        *,
        limits: Callable[[str], Limits | None] = configured_limits,
        stage: Callable[[], str] | None = None,
        mode: Callable[[], str] | None = None,
        approve_above: Callable[[str], Decimal | None] | None = None,
        breaker_failures: Callable[[], int] | None = None,
        attribution: Callable[[], None] | None = None,
    ) -> None:
        self._risk_guard = risk_guard
        self._limits = limits
        self._stage = stage or (lambda: str(risk_guard.limits.stage))
        self._mode = mode or (lambda: str(cfg("payments.mode", "paper")))
        self._approve_above = approve_above or _configured_approval
        self._breaker_failures = breaker_failures or (
            lambda: int(cfg("payments.breaker_failures", 3))
        )
        self._attribution = attribution
        self._consecutive_failures = 0
        self._breaker_open = False

    def mode(self) -> str:
        return self._mode()

    def stage(self) -> str:
        return self._stage()

    @property
    def halted(self) -> bool:
        return bool(self._risk_guard.is_halted)

    def halt(self, reason: str) -> None:
        self._risk_guard.halt(reason)

    @property
    def breaker_open(self) -> bool:
        return self._breaker_open

    def admit(
        self,
        amount: Any,
        currency: str,
        rail: str,
        request_id: str,
        *,
        trailing_24h: Decimal = Decimal(0),
        live: bool = False,
        approved: bool = False,
    ) -> dict[str, Any]:
        """Return the admission record or raise a closed :class:`Refusal`."""
        value = decimal_amount(amount)
        if self._risk_guard.is_halted:
            raise Refusal("KILL_SWITCH_ACTIVE", "trading is halted")
        if self._breaker_open:
            raise Refusal("BREAKER_OPEN")
        if self._attribution is not None:
            self._attribution()
        if live and (self._mode() != "live" or self._stage() != LIVE_STAGE):
            raise Refusal("PAYMENTS_LIVE_NOT_ENABLED")
        limits = self._limits(currency)
        if limits is None:
            if live:
                raise Refusal("SPEND_LIMIT_EXCEEDED", "no limit is configured")
        elif value > limits.per_tx or trailing_24h + value > limits.daily:
            raise Refusal("SPEND_LIMIT_EXCEEDED")
        threshold = self._approve_above(currency)
        if threshold is not None and value > threshold and not approved:
            raise Refusal("APPROVAL_REQUIRED")
        return {
            "admitted": True,
            "amount": str(value),
            "currency": currency,
            "rail": rail,
            "request_id": request_id,
            "mode": self._mode(),
            "stage": self._stage(),
        }

    def guard_effect(self) -> None:
        """Kill switch, breaker and attribution for an effect that moves no value."""
        if self._risk_guard.is_halted:
            raise Refusal("KILL_SWITCH_ACTIVE", "trading is halted")
        if self._breaker_open:
            raise Refusal("BREAKER_OPEN")
        if self._attribution is not None:
            self._attribution()

    def record_success(self, rail: str) -> None:
        self._consecutive_failures = 0

    def record_failure(self, rail: str) -> None:
        """Count one rail failure or rejected payment; trip the breaker at the limit."""
        self._consecutive_failures += 1
        if self._consecutive_failures >= self._breaker_failures():
            self._breaker_open = True
            self._risk_guard.halt(f"payment circuit breaker open on {rail}")

    def reset_breaker(self) -> None:
        self._breaker_open = False
        self._consecutive_failures = 0


def _configured_approval(currency: str) -> Decimal | None:
    value = cfg("payments.approve_above", "")
    return None if value == "" else Decimal(str(value))
