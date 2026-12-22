"""Order Management MCP Tools — CONCEPT:EX-AHE.harness.ee-8."""

import json
from typing import Any

from pydantic import Field

from emerald_exchange._cfg import Refusal, refusal_payload
from emerald_exchange.backends import (
    ExchangeBackend,
    OrderSide,
    OrderStatus,
    OrderType,
    PaperBackend,
)
from emerald_exchange.live_gate import LIVE_CLOSED
from emerald_exchange.risk_guards import RiskGuard


def _known_open_orders(backend: ExchangeBackend) -> int | None:
    """Open orders counted without calling a venue; None when not known locally."""
    if not isinstance(backend, PaperBackend):
        return None
    open_states = (OrderStatus.PENDING, OrderStatus.SUBMITTED, OrderStatus.PARTIAL)
    return sum(o.status in open_states for o in backend.list_orders(limit=10**9))


def register_order_tools(
    mcp: Any, backend: ExchangeBackend, risk_guard: RiskGuard
) -> None:
    """Register order management tools. All orders go through risk guard."""

    @mcp.tool(tags=["orders"])
    def emerald_orders(
        action: str,
        symbol: str = "",
        side: str = Field(default="buy", description="buy or sell"),
        qty: float = 0.0,
        order_type: str = "market",
        limit_price: float = 0.0,
        order_id: str = "",
    ) -> str:
        """Order management with pre-trade risk validation. CONCEPT:EX-AHE.harness.ee-8

        Actions:
        - 'submit': Submit an order (goes through risk guard)
        - 'cancel': Cancel an existing order
        - 'status': Get order status
        """
        if action == "submit":
            if not symbol or qty <= 0:
                return json.dumps({"error": "symbol and qty > 0 required"})

            if backend.mode != "paper":
                return json.dumps({"error": LIVE_CLOSED, "approved": False})

            # Pre-trade risk check. A market order is valued at the quote, so a
            # limit price sent with it cannot lower the counted value.
            acct = backend.get_account()
            limit = limit_price if OrderType(order_type) != OrderType.MARKET else 0.0
            price = limit if limit > 0 else backend.get_quote(symbol).last
            check = risk_guard.pre_trade_check(
                symbol, qty, price, acct.equity, acct.cash
            )
            if not check.approved:
                return json.dumps(
                    {
                        "error": check.reason,
                        "approved": False,
                        "risk_score": check.risk_score,
                    }
                )

            # The guard returns the quantity it approved, sized down if needed.
            final_qty = check.adjusted_qty
            result = backend.submit_order(
                symbol,
                OrderSide(side),
                final_qty,
                OrderType(order_type),
                limit_price if limit_price > 0 else None,
            )
            return json.dumps(
                {
                    "order_id": result.order_id,
                    "status": result.status,
                    "filled_qty": result.filled_qty,
                    "avg_price": result.average_price,
                    "fees": result.fees,
                    "exchange": result.exchange,
                    "risk_check": check.reason,
                    "risk_score": check.risk_score,
                }
            )

        elif action == "cancel":
            if not order_id:
                return json.dumps({"error": "order_id required"})
            ok = backend.cancel_order(order_id)
            return json.dumps({"order_id": order_id, "cancelled": ok})

        elif action == "status":
            if not order_id:
                return json.dumps({"error": "order_id required"})
            result = backend.get_order_status(order_id)
            return json.dumps(
                {
                    "order_id": result.order_id,
                    "status": result.status,
                    "filled_qty": result.filled_qty,
                    "avg_price": result.average_price,
                }
            )

        return json.dumps({"error": f"Unknown action: {action}"})

    @mcp.tool(tags=["orders"])
    def emerald_orders_halt(
        reason: str = "Manual kill switch via MCP", idempotency_key: str = ""
    ) -> str:
        """Stop ALL new orders and payments at once. Cancels no open order."""
        return json.dumps(risk_guard.stop(reason, _known_open_orders(backend)))

    @mcp.tool(tags=["orders"])
    def emerald_orders_resume() -> str:
        """Lift the halt, so that orders and payments run again."""
        try:
            risk_guard.resume()
        except Refusal as exc:
            return json.dumps(refusal_payload(exc))
        return json.dumps({"status": "RESUMED"})
