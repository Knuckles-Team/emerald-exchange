"""Order Management MCP Tools — CONCEPT:EX-AHE.harness.ee-8."""

import json
from contextlib import nullcontext
from typing import Any, Literal

from pydantic import Field

from emerald_exchange.backends import ExchangeBackend, OrderSide, OrderType
from emerald_exchange.order_machine import (
    OrderMachineRefusal,
    approved_live_order,
    order_digest,
)
from emerald_exchange.risk_guards import GuardRefusal, RiskGuard

MODES = ("paper", "live")


def _approval_state(confirmation: dict[str, Any] | None, digest: str) -> str:
    """``ok``, ``missing`` or ``mismatch``: a human approval (WalletConfirmation) of this digest."""
    from pydantic import ValidationError
    from scion_sdk.writeback.wallet_intent import WalletConfirmation

    if not confirmation:
        return "missing"
    try:
        held = WalletConfirmation.model_validate(confirmation).plan_digest
    except ValidationError:
        return "missing"
    return "ok" if held == digest else "mismatch"


def _refusal(code: str, message: str, **detail: Any) -> str:
    return json.dumps({"error": code, "approved": False, "message": message, **detail})


def _mode_gate(backend: ExchangeBackend, mode: str) -> str | None:
    """A refusal when the mode is not named, or a live order has no live backend."""
    if mode not in MODES:
        return _refusal("MODE_REQUIRED", "mode must be paper or live")
    if mode == "live" and backend.mode != "live":
        return _refusal("LIVE_NOT_CONFIGURED", "the configured backend is not live")
    return None


def _live_approval_gate(
    confirmation: dict[str, Any] | None,
    proposal: dict[str, Any],
    digest: str,
) -> str | None:
    """A refusal unless the approval is of exactly the order that goes to the venue.

    The proposal carries the final, risk-sized order and its digest, so what a human
    approves is what is sent; an approval of anything else needs a new approval.
    """
    state = _approval_state(confirmation, digest)
    if state == "ok":
        return None
    if state == "mismatch":
        return _refusal(
            "APPROVAL_DIGEST_MISMATCH",
            "the approval is not of the order that would be sent; approve this proposal",
            proposal=proposal,
            digest=digest,
        )
    return _refusal(
        "LIVE_REQUIRES_APPROVAL",
        "a human approval of this order is required",
        proposal=proposal,
        digest=digest,
    )


def submit_order(
    backend: ExchangeBackend,
    paper_backend: ExchangeBackend,
    risk_guard: RiskGuard,
    *,
    symbol: str,
    side: str,
    qty: float,
    order_type: str,
    limit_price: float,
    mode: str,
    confirmation: dict[str, Any] | None,
) -> str:
    """One guarded order on the backend its mode names; the answer carries the mode."""
    if not symbol or qty <= 0:
        return json.dumps({"error": "symbol and qty > 0 required"})
    gate = _mode_gate(backend, mode)
    if gate is not None:
        return gate
    target = paper_backend if mode == "paper" else backend

    # Pre-trade risk check: the sizing is decided before any approval is proposed.
    acct = target.get_account()
    price = limit_price if limit_price > 0 else target.get_quote(symbol).last
    if price <= 0:
        price = 100.0  # Fallback for paper

    is_live = mode == "live"
    check = risk_guard.pre_trade_check(
        symbol,
        qty,
        price,
        acct.equity,
        acct.cash,
        is_live,
        human_approved=is_live,
    )
    if not check.approved:
        return json.dumps(
            {
                "error": check.reason,
                "code": check.code,
                "approved": False,
                "risk_score": check.risk_score,
            }
        )

    final_qty = check.adjusted_qty if check.adjusted_qty > 0 else qty
    digest = order_digest(symbol, side, final_qty, order_type, limit_price)
    if is_live:
        proposal = {
            "symbol": symbol,
            "side": side,
            "qty": final_qty,
            "order_type": order_type,
            "limit_price": limit_price,
        }
        gate = _live_approval_gate(confirmation, proposal, digest)
        if gate is not None:
            return gate
    try:
        with approved_live_order(digest) if is_live else nullcontext():
            result = target.submit_order(
                symbol,
                OrderSide(side),
                final_qty,
                OrderType(order_type),
                limit_price if limit_price > 0 else None,
            )
    except OrderMachineRefusal as refused:
        return _refusal(refused.code, str(refused))
    return json.dumps(
        {
            "order_id": result.order_id,
            "status": result.status,
            "filled_qty": result.filled_qty,
            "avg_price": result.average_price,
            "fees": result.fees,
            "exchange": result.exchange,
            "mode": mode,
            "risk_check": check.reason,
            "risk_score": check.risk_score,
        }
    )


def register_order_tools(
    mcp: Any,
    backend: ExchangeBackend,
    risk_guard: RiskGuard,
    paper_backend: ExchangeBackend | None = None,
) -> None:
    """Register order management tools. All orders go through risk guard.

    A submit names its ``mode``, ``paper`` or ``live``, with no default. Paper goes only to
    ``paper_backend``; live goes to the configured backend, only when that backend is live and
    the call carries a human approval of exactly this order.
    """
    if paper_backend is None:
        from emerald_exchange.backends import PaperBackend

        paper_backend = PaperBackend()

    @mcp.tool(tags=["orders"])
    def emerald_orders_submit(
        mode: Literal["paper", "live"] = Field(
            ...,
            description="paper or live, required, no default",
        ),
        symbol: str = "",
        side: str = Field(default="buy", description="buy or sell"),
        qty: float = 0.0,
        order_type: str = "market",
        limit_price: float = 0.0,
        confirmation: dict[str, Any] | None = Field(
            default=None,
            description="mode live: the human approval (confirmed_by, confirmed_at_ms, plan_digest) of this order",
        ),
    ) -> str:
        """Submit an order through the risk guard on the backend its mode names.

        Paper never reaches a live venue. Live needs a live backend and a human approval
        whose plan_digest is the sha256 of the canonical order (see order_digest).
        """
        return submit_order(
            backend,
            paper_backend,
            risk_guard,
            symbol=symbol,
            side=side,
            qty=qty,
            order_type=order_type,
            limit_price=limit_price,
            mode=mode,
            confirmation=confirmation,
        )

    @mcp.tool(tags=["orders"])
    def emerald_orders(
        action: str,
        symbol: str = "",
        side: str = Field(default="buy", description="buy or sell"),
        qty: float = 0.0,
        order_type: str = "market",
        limit_price: float = 0.0,
        order_id: str = "",
        approval_token: str = Field(
            default="", description="resume: the human approval token"
        ),
    ) -> str:
        """Order management with pre-trade risk validation. CONCEPT:EX-AHE.harness.ee-8

        Submitting is its own tool, emerald_orders_submit, because it must name its mode.

        Actions:
        - 'cancel': Cancel an existing order
        - 'status': Get order status
        - 'halt': Emergency kill switch — halts ALL trading
        - 'resume': Resume trading after halt; needs the human approval_token
        """
        if action == "halt":
            risk_guard.halt("Manual kill switch via MCP")
            return json.dumps({"status": "HALTED", "message": "All trading halted"})

        if action == "resume":
            try:
                risk_guard.resume(approval_token or None)
            except GuardRefusal as refused:
                return _refusal(refused.code, str(refused))
            return json.dumps({"status": "RESUMED"})

        if action == "cancel":
            if not order_id:
                return json.dumps({"error": "order_id required"})
            try:
                ok = backend.cancel_order(order_id)
            except OrderMachineRefusal as refused:
                return _refusal(refused.code, str(refused))
            return json.dumps({"order_id": order_id, "cancelled": ok})

        elif action == "status":
            if not order_id:
                return json.dumps({"error": "order_id required"})
            try:
                result = backend.get_order_status(order_id)
            except OrderMachineRefusal as refused:
                return _refusal(refused.code, str(refused))
            return json.dumps(
                {
                    "order_id": result.order_id,
                    "status": result.status,
                    "filled_qty": result.filled_qty,
                    "avg_price": result.average_price,
                }
            )

        return json.dumps({"error": f"Unknown action: {action}"})
