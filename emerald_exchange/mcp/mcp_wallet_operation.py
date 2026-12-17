"""Served wallet operation tool: arbora ``finance.wallet_operation`` lands here.

CONCEPT:EX-AHE.harness.ee-8. The tool accepts one ``WalletExecutionEnvelope``
and hands it to the SDK write-back runner as ``ops["wallet_envelope"]``. The
SDK proof gate and governed apply run first; the venue call happens only
inside :class:`WalletOperationSink` after both succeed. The connector holds no
signing key for the user wallet, and every refusal is the SDK's own code with
zero venue calls. The sink still submits through ``RiskGuard``.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from emerald_exchange.backends import OrderSide, OrderType

logger = logging.getLogger(__name__)

TARGET = "emerald_wallet"
ENABLE_FLAG = "EMERALD_ENABLE_WALLET_OPERATION"


class WalletOperationSink:
    """Venue write-back that runs only behind the SDK wallet proof gate."""

    domain = TARGET
    enable_flag = ENABLE_FLAG
    risk_tier = "standard"
    requires_wallet_proof = True

    def __init__(self, risk_guard: Any = None) -> None:
        self._risk_guard = risk_guard

    @staticmethod
    def _order(ops: dict[str, Any]) -> dict[str, Any] | None:
        envelope = ops.get("wallet_envelope") or {}
        intent = envelope.get("intent") if isinstance(envelope, dict) else None
        if intent is None and hasattr(envelope, "intent"):
            intent = envelope.intent.model_dump(mode="json")
        if not intent or intent.get("operation_id") != "place_order":
            return None
        params = intent.get("params") or {}
        if not params.get("symbol") or float(params.get("qty") or 0) <= 0:
            return None
        return dict(params)

    def run(self, ctx: Any, ops: dict[str, Any], *, dry_run: bool) -> Any:
        from scion_sdk.writeback_sinks.core import WritebackResult

        result = WritebackResult(target=self.domain)
        order = self._order(ops)
        if order is None:
            result.skipped += 1
            return result
        if dry_run:
            result.proposals.append({"op": "place_order", **order})
            return result
        backend = ctx.backend
        qty = float(order["qty"])
        limit = float(order.get("limit_price") or 0)
        if self._risk_guard is not None:
            account = backend.get_account()
            price = limit if limit > 0 else backend.get_quote(order["symbol"]).last
            check = self._risk_guard.pre_trade_check(
                order["symbol"],
                qty,
                price,
                account.equity,
                account.cash,
                backend.mode == "live",
            )
            if not check.approved:
                result.errors += 1
                result.proposals.append({"refused": check.reason})
                return result
            qty = check.adjusted_qty if check.adjusted_qty > 0 else qty
        backend.submit_order(
            order["symbol"],
            OrderSide(order.get("side", "buy")),
            qty,
            OrderType(order.get("order_type", "market")),
            limit if limit > 0 else None,
        )
        result.created += 1
        return result


def register_wallet_operation_tools(
    mcp: Any, backend: Any, risk_guard: Any = None
) -> None:
    """Register ``wallet_operation_apply`` and bind the sink to this backend."""
    from scion_sdk.writeback_sinks.core import register_sink

    register_sink(WalletOperationSink(risk_guard))

    @mcp.tool(
        tags=["wallet_operation"],
        annotations={"readOnlyHint": False, "destructiveHint": True},
    )
    def wallet_operation_apply(
        wallet_envelope: dict[str, Any], dry_run: bool = True
    ) -> str:
        """Apply one wallet operation through the SDK proof gate. CONCEPT:EX-AHE.harness.ee-8

        ``wallet_envelope`` is a WalletExecutionEnvelope: the intent, its
        confirmation and the proof. Previews by default. The venue is called
        only inside the sink after the proof and governed apply succeed; any
        refusal returns the SDK refusal fields unchanged and calls no venue.
        """
        from scion_sdk.writeback_sinks.runner import run_writeback

        manifest = run_writeback(
            TARGET,
            backend=backend,
            dry_run=dry_run,
            wallet_envelope=wallet_envelope,
        )
        return json.dumps(manifest, default=str)
