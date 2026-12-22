"""Payments tool domain: one typed tool per operation. CONCEPT:EX-AHE.harness.ee-10.

Operators set limits in configuration, never through a tool. Only ``send`` and
``halt`` change state.
"""

from __future__ import annotations

from typing import Any

from emerald_exchange.effects import person_confirmed
from emerald_exchange.mcp._refusals import json_tool
from emerald_exchange.payments.service import PaymentService

_READ = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}
_WRITE = {"readOnlyHint": False, "destructiveHint": True, "openWorldHint": True}
_HALT = {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}


def default_service(risk_guard: Any, xrpl_session: Any = None) -> PaymentService:
    """Paper rail by default; the ledger and stablecoin rails are named, never implied."""
    from emerald_exchange.payments.governor import PaymentGovernor
    from emerald_exchange.payments.rails import LedgerRail, PaperRail, StablecoinRail
    from emerald_exchange.xrpl.session import default_session

    session = xrpl_session or default_session(risk_guard)
    rails = {
        "paper": PaperRail(),
        "ledger": LedgerRail(session),
        "stablecoin": StablecoinRail(),
    }
    return PaymentService(PaymentGovernor(risk_guard), rails)


def register_payments_tools(
    mcp: Any, risk_guard: Any = None, service: PaymentService | None = None
) -> None:
    """Register the ``emerald_payments_*`` tools."""
    from emerald_exchange.risk_guards import RiskGuard

    state = service or default_service(risk_guard or RiskGuard())

    def tool(name: str, annotations: dict[str, Any]) -> Any:
        return mcp.tool(
            name=f"emerald_payments_{name}", tags={"payments"}, annotations=annotations
        )

    @tool("send", _WRITE)
    @json_tool
    def send(
        rail: str,
        to: str,
        amount: str,
        currency: str,
        request_id: str,
        live: bool = False,
    ) -> dict[str, Any]:
        """Send a paper payment on a named rail. A live payment is refused (LIVE_CLOSED)."""
        return state.send(
            rail,
            to,
            amount,
            currency,
            request_id,
            live=live,
            approved=person_confirmed(),
        )

    @tool("get_balance", _READ)
    @json_tool
    def get_balance(rail: str, currency: str, live: bool = False) -> dict[str, Any]:
        """Balance on a named rail (simulated unless live)."""
        return state.get_balance(rail, currency, live=live)

    @tool("get_spend_limits", _READ)
    @json_tool
    def get_spend_limits(currency: str) -> dict[str, Any]:
        """Operator-configured limits, approval threshold, mode, stage and halt state."""
        return state.get_spend_limits(currency)

    @tool("get_payment", _READ)
    @json_tool
    def get_payment(payment_id: str) -> dict[str, Any]:
        """One payment record by id."""
        return state.get_payment(payment_id)

    @tool("list_payments", _READ)
    @json_tool
    def list_payments(limit: int = 50) -> dict[str, Any]:
        """Recent payment records."""
        return {"payments": state.list_payments(limit)}

    @tool("list_pending_approvals", _READ)
    @json_tool
    def list_pending_approvals() -> dict[str, Any]:
        """Sends refused for want of a confirmation."""
        return {"pending": state.list_pending_approvals()}

    @tool("halt", _HALT)
    @json_tool
    def halt(
        reason: str = "Manual kill switch via MCP", idempotency_key: str = ""
    ) -> dict[str, Any]:
        """Stop every outbound payment and order at once (the shared kill switch)."""
        return state.halt(reason)
