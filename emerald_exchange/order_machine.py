"""The order lifecycle is one explicit machine (EMERALD-OPS-R028, R028.1).

An order's ``status`` is a state of one closed machine, kept on the order record and changed
only by :func:`transition`. A backend adapter reports what its venue says through
:func:`reported` and :func:`venue_status`; it never assigns ``status``. A venue status the
machine does not know is refused ``ORDER_STATUS_UNKNOWN``, never read as ``PENDING``. The
order's ``mode`` is fixed when the record is made and never changes.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any

__all__ = [
    "EDGES",
    "TERMINALS",
    "ExecutionResult",
    "OrderEvent",
    "OrderMachineRefusal",
    "OrderStatus",
    "OrderStatusUnknown",
    "OrderTransitionRefused",
    "TradingMode",
    "approved_live_order",
    "order_digest",
    "reported",
    "transition",
    "venue_status",
]


class OrderStatus(StrEnum):
    PENDING = "pending"
    SUBMITTED = "submitted"
    PARTIAL = "partial"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class TradingMode(StrEnum):
    PAPER = "paper"
    LIVE = "live"


class OrderEvent(StrEnum):
    SUBMIT = "submit"
    REJECT = "reject"
    PARTIAL_FILL = "partial_fill"
    FILL = "fill"
    CANCEL = "cancel"


_S, _E = OrderStatus, OrderEvent
#: Every legal edge. ``fill`` from ``PENDING`` is for a paper order only, and ``partial_fill``
#: only raises ``filled_qty``; both guards are decided in :func:`transition`.
EDGES: Mapping[tuple[OrderStatus, OrderEvent], OrderStatus] = MappingProxyType(
    {
        (_S.PENDING, _E.SUBMIT): _S.SUBMITTED,
        (_S.PENDING, _E.REJECT): _S.REJECTED,
        (_S.SUBMITTED, _E.REJECT): _S.REJECTED,
        (_S.SUBMITTED, _E.PARTIAL_FILL): _S.PARTIAL,
        (_S.PARTIAL, _E.PARTIAL_FILL): _S.PARTIAL,
        (_S.SUBMITTED, _E.FILL): _S.FILLED,
        (_S.PARTIAL, _E.FILL): _S.FILLED,
        (_S.PENDING, _E.FILL): _S.FILLED,
        (_S.PENDING, _E.CANCEL): _S.CANCELLED,
        (_S.SUBMITTED, _E.CANCEL): _S.CANCELLED,
        (_S.PARTIAL, _E.CANCEL): _S.CANCELLED,
    }
)
TERMINALS = frozenset({_S.FILLED, _S.CANCELLED, _S.REJECTED})


class OrderMachineRefusal(Exception):
    """A typed refusal of the order machine; ``code`` and ``detail`` go to the caller."""

    code = "ORDER_MACHINE_REFUSED"

    def __init__(self, message: str, **detail: Any) -> None:
        super().__init__(message)
        self.detail = detail


class OrderTransitionRefused(OrderMachineRefusal):
    code = "ORDER_TRANSITION_REFUSED"

    def __init__(self, state: OrderStatus, event: OrderEvent, why: str = "") -> None:
        super().__init__(
            f"{self.code}: a {state} order cannot take {event}{': ' + why if why else ''}",
            state=str(state),
            event=str(event),
        )


class OrderStatusUnknown(OrderMachineRefusal):
    code = "ORDER_STATUS_UNKNOWN"

    def __init__(self, venue: str, raw: object) -> None:
        super().__init__(
            f"{self.code}: {venue} reported a status the machine does not know",
            venue=venue,
            reported=str(raw),
        )


def order_digest(
    symbol: str, side: str, qty: float, order_type: str, limit_price: float
) -> str:
    """The plan digest a human approves for one live order: sha256 of its canonical JSON."""
    plan = {
        "symbol": symbol,
        "side": side,
        "qty": qty,
        "order_type": order_type,
        "limit_price": limit_price,
    }
    return hashlib.sha256(
        json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


_approved: ContextVar[str | None] = ContextVar("live_order_approval", default=None)


@contextmanager
def approved_live_order(digest: str) -> Iterator[None]:
    """Open the scope in which a live order's ``submit`` edge may be taken.

    The caller verified a human confirmation whose ``plan_digest`` is ``digest`` and that
    ``digest`` is the digest of the order being submitted (EMERALD-OPS-R028.1).
    """
    token = _approved.set(digest)
    try:
        yield
    finally:
        _approved.reset(token)


@dataclass
class ExecutionResult:
    """One order record. ``status`` moves only through :func:`transition`; ``mode`` never moves."""

    order_id: str
    filled_qty: float
    average_price: float
    fees: float
    exchange: str
    timestamp: str = ""
    raw: dict[str, Any] = field(default_factory=dict)
    mode: TradingMode = TradingMode.PAPER
    status: OrderStatus = field(default=OrderStatus.PENDING, init=False)

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(UTC).isoformat()

    def __setattr__(self, name: str, value: Any) -> None:
        if name in ("status", "mode") and name in self.__dict__:
            raise AttributeError(
                f"{name} is set once; an order's status changes only through transition"
            )
        object.__setattr__(self, name, value)


def transition(
    order: ExecutionResult,
    event: OrderEvent,
    *,
    filled_qty: float | None = None,
    observed: bool = False,
) -> OrderStatus:
    """The one function that decides every edge; it is the only writer of ``status``.

    ``observed`` is a record of an order the venue already holds, made by reading it; only
    an order placed here takes the live ``submit`` guard.
    """
    state = order.status
    target = EDGES.get((state, event))
    if target is None:
        raise OrderTransitionRefused(state, event)
    if (
        event is OrderEvent.SUBMIT
        and order.mode is TradingMode.LIVE
        and not observed
        and _approved.get() is None
    ):
        raise OrderTransitionRefused(
            state,
            event,
            "a live order is submitted only with a human approval of its digest",
        )
    if event is OrderEvent.FILL and state is OrderStatus.PENDING:
        if order.mode is not TradingMode.PAPER:
            raise OrderTransitionRefused(
                state, event, "only a paper order fills unsubmitted"
            )
    if event is OrderEvent.PARTIAL_FILL and not (
        filled_qty is not None and filled_qty > order.filled_qty
    ):
        raise OrderTransitionRefused(
            state, event, "a partial fill only raises filled_qty"
        )
    if filled_qty is not None:
        if filled_qty < order.filled_qty:
            raise OrderTransitionRefused(state, event, "filled_qty never falls")
        object.__setattr__(order, "filled_qty", filled_qty)
    object.__setattr__(order, "status", target)
    return target


def _path(mode: TradingMode, status: OrderStatus) -> tuple[OrderEvent, ...]:
    """The events that take a new order to the state its venue reported."""
    E = OrderEvent
    paths: dict[OrderStatus, tuple[OrderEvent, ...]] = {
        OrderStatus.PENDING: (),
        OrderStatus.SUBMITTED: (E.SUBMIT,),
        OrderStatus.PARTIAL: (E.SUBMIT, E.PARTIAL_FILL),
        OrderStatus.FILLED: (E.FILL,)
        if mode is TradingMode.PAPER
        else (E.SUBMIT, E.FILL),
        OrderStatus.CANCELLED: (E.CANCEL,),
        OrderStatus.REJECTED: (E.REJECT,),
    }
    return paths[status]


def reported(
    status: OrderStatus, *, observed: bool = False, **fields: Any
) -> ExecutionResult:
    """A record of an order the venue reports in ``status``, reached through the machine.

    ``filled_qty`` is applied by the fill events, so a partial or full fill is checked like
    any other edge; for the other states it is carried as reported.
    """
    quantity = float(fields.pop("filled_qty", 0.0))
    fills = status in (OrderStatus.PARTIAL, OrderStatus.FILLED)
    order = ExecutionResult(filled_qty=0.0 if fills else quantity, **fields)
    for event in _path(order.mode, status):
        carries = event in (OrderEvent.PARTIAL_FILL, OrderEvent.FILL)
        transition(
            order,
            event,
            filled_qty=quantity if carries else None,
            observed=observed,
        )
    return order


def venue_status(
    venue: str, table: Mapping[str, OrderStatus], raw: object
) -> OrderStatus:
    """The machine state a venue's status names; an unknown one is refused, never ``PENDING``."""
    found = table.get(str(raw).lower())
    if found is None:
        raise OrderStatusUnknown(venue, raw)
    return found
