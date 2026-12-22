"""Payment rails: the seam between the governor and a value-moving system.

A rail holds no limit, halt or approval logic; the governor owns those. Every
send names its rail; there is no default rail and no fallback between rails.
"""

from __future__ import annotations

import importlib.util
import itertools
import logging
from collections.abc import Callable, Mapping
from decimal import Decimal
from typing import Any, Protocol, runtime_checkable

from emerald_exchange._cfg import Refusal, cfg

EXTRA = "payments"
TRAIL_UNREADABLE = "PAYMENTS_TRAIL_UNREADABLE"
logger = logging.getLogger(__name__)


def require_library(module: str) -> None:
    """Refuse with ``PAYMENTS_EXTRA_MISSING`` (naming the extra) when ``module`` is absent."""
    try:
        present = importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        present = False
    if not present:
        raise Refusal("PAYMENTS_EXTRA_MISSING", f"install the '{EXTRA}' extra")


def _from_trail(read: Callable[[], Decimal]) -> Decimal:
    """The spent amount a trail reports; an unreadable trail refuses."""
    try:
        spent = Decimal(read())
    except Exception as exc:
        logger.warning("Operation failed: error_type=%s", type(exc).__name__)
        raise Refusal(TRAIL_UNREADABLE) from None
    if not spent.is_finite() or spent < 0:
        raise Refusal(TRAIL_UNREADABLE)
    return spent


@runtime_checkable
class PaymentRail(Protocol):
    name: str

    def require_extra(self) -> None: ...
    def quote(self, to: str, amount: str, currency: str) -> dict[str, Any]: ...
    def send(
        self,
        to: str,
        amount: str,
        currency: str,
        request_id: str,
        confirmation: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]: ...
    def status(self, reference: str) -> dict[str, Any]: ...
    def balance(self, currency: str) -> dict[str, Any]: ...
    def spent_24h(self, currency: str) -> Decimal: ...


class PaperRail:
    """Simulated rail: synthetic ids, a simulated balance, no signing and no network."""

    name = "paper"

    def __init__(self, initial: Mapping[str, str] | None = None) -> None:
        self._balances: dict[str, Decimal] = {
            cur: Decimal(v) for cur, v in (initial or {}).items()
        }
        self._sent: list[tuple[str, Decimal]] = []
        self._counter = itertools.count(1)
        self._receipts: dict[str, dict[str, Any]] = {}

    def require_extra(self) -> None:
        return None

    def _opening(self, currency: str) -> Decimal:
        return Decimal(str(cfg(f"payments.paper.balance_{currency.lower()}", "0")))

    def quote(self, to: str, amount: str, currency: str) -> dict[str, Any]:
        return {"rail": self.name, "fee": "0", "currency": currency, "simulated": True}

    def send(
        self,
        to: str,
        amount: str,
        currency: str,
        request_id: str,
        confirmation: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        value = Decimal(amount)
        balance = self._balances.setdefault(currency, self._opening(currency))
        if value > balance:
            raise Refusal("INSUFFICIENT_BALANCE")
        self._balances[currency] = balance - value
        self._sent.append((currency, value))
        reference = f"paper-{next(self._counter):06d}"
        receipt = {
            "reference": reference,
            "hash": reference,
            "simulated": True,
            "sender": "paper:agent",
            "balance_after": str(self._balances[currency]),
        }
        self._receipts[reference] = receipt
        return receipt

    def status(self, reference: str) -> dict[str, Any]:
        if reference not in self._receipts:
            raise Refusal("PAYMENT_NOT_FOUND")
        return {"reference": reference, "state": "simulated"}

    def balance(self, currency: str) -> dict[str, Any]:
        value = self._balances.get(currency, self._opening(currency))
        return {"currency": currency, "balance": str(value), "simulated": True}

    def spent_24h(self, currency: str) -> Decimal:
        return sum((v for c, v in self._sent if c == currency), Decimal(0))


class LedgerRail:
    """The XRP Ledger rail: wraps the XRPL payment path unchanged."""

    name = "ledger"

    def __init__(self, session: Any, wallet_ref: str = "") -> None:
        self._session = session
        self._wallet_ref = wallet_ref or str(cfg("payments.ledger.wallet_ref", ""))

    def require_extra(self) -> None:
        require_library("xrpl")

    def _address(self) -> str:
        from emerald_exchange.xrpl.wallet import load_wallet

        return str(load_wallet(self._session.store, self._wallet_ref).classic_address)

    def _pay(self, to, amount, currency, request_id, execute, confirmation):
        from emerald_exchange.xrpl import payments

        fn = {"XRP": payments.send_xrp, "RLUSD": payments.send_rlusd}.get(currency)
        if fn is None:
            raise Refusal("PAYMENTS_CURRENCY_UNSUPPORTED")
        return fn(
            self._session,
            to,
            amount,
            self._wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    def quote(self, to: str, amount: str, currency: str) -> dict[str, Any]:
        plan = self._pay(to, amount, currency, "quote", False, None)
        return {
            "rail": self.name,
            "fee_drops": plan["fee_drops"],
            "plan_digest": plan["plan_digest"],
        }

    def send(
        self, to, amount, currency, request_id, confirmation=None
    ) -> dict[str, Any]:
        done = self._pay(to, amount, currency, request_id, True, confirmation)
        return {
            **done,
            "reference": done.get("hash"),
            "sender": self._address(),
            "simulated": False,
        }

    def status(self, reference: str) -> dict[str, Any]:
        found = self._session.client().request("tx", transaction=reference)
        return {
            "reference": reference,
            "validated": found.get("validated"),
            "result": found.get("meta", {}).get("TransactionResult"),
        }

    def balance(self, currency: str) -> dict[str, Any]:
        from emerald_exchange.xrpl import account

        client = self._session.client()
        if currency == "XRP":
            data = account.account_info(client, self._address())["account_data"]
            return {"currency": currency, "balance": data["Balance"], "unit": "drops"}
        lines = account.account_lines(client, self._address()).get("lines", [])
        return {"currency": currency, "lines": lines}

    def spent_24h(self, currency: str) -> Decimal:
        from emerald_exchange.xrpl import risk

        return _from_trail(
            lambda: risk.trailing_24h(self._session.client(), self._address(), currency)
        )


class StablecoinRail:
    """EVM stablecoin rail (x402 exact scheme). Signing is an injected provider."""

    name = "stablecoin"

    def __init__(
        self,
        signer: Callable[..., Mapping[str, Any]] | None = None,
        trail: Callable[[str], Decimal] | None = None,
    ) -> None:
        self._signer = signer
        #: Reads the value sent in the last 24 hours from the signer's trail.
        self._trail = trail

    def require_extra(self) -> None:
        if self._signer is None:
            require_library("eth_account")

    def _need_signer(self) -> Callable[..., Mapping[str, Any]]:
        if self._signer is None:
            raise Refusal("PAYMENTS_WALLET_UNSET")
        return self._signer

    def quote(self, to: str, amount: str, currency: str) -> dict[str, Any]:
        return {"rail": self.name, "currency": currency, "amount": amount}

    def send(
        self, to, amount, currency, request_id, confirmation=None
    ) -> dict[str, Any]:
        out = dict(self._need_signer()(to, amount, currency, request_id))
        return {"reference": out.get("hash"), "simulated": False, **out}

    def status(self, reference: str) -> dict[str, Any]:
        self._need_signer()
        return {"reference": reference, "state": "unknown"}

    def balance(self, currency: str) -> dict[str, Any]:
        self._need_signer()
        return {"currency": currency}

    def spent_24h(self, currency: str) -> Decimal:
        trail = self._trail
        if trail is None:
            raise Refusal(TRAIL_UNREADABLE, "no trail is configured")
        return _from_trail(lambda: trail(currency))
