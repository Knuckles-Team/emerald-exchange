"""x402 purchase tool: preview a price, pay in RLUSD and retry once.

CONCEPT:EX-AHE.harness.ee-9. Payments pass the shared XRPL attribution, spending
limit and kill switch, and execute only with a confirmation of the plan digest.
"""

from __future__ import annotations

import json
from typing import Any

from emerald_exchange._cfg import Refusal, refusal_payload
from emerald_exchange.xrpl.session import XrplSession, default_session


def register_x402_tools(
    mcp: Any,
    risk_guard: Any = None,
    session: XrplSession | None = None,
    transport: Any = None,
) -> None:
    """Register the x402 tool and the referenced agentic-wallet skill resource."""
    from emerald_exchange.risk_guards import RiskGuard
    from emerald_exchange.x402 import client, skill_reference
    from emerald_exchange.x402.models import parse_request

    state = session or default_session(risk_guard or RiskGuard())
    send = transport or client.governed_transport

    @mcp.tool(tags=["x402"])
    def emerald_x402(
        action: str,
        resource: str = "",
        max_amount: str = "",
        method: str = "GET",
        currency: str = "RLUSD",
        chain: str = "xrpl",
        wallet_ref: str = "",
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> str:
        """Buy a resource behind an HTTP 402 paywall. CONCEPT:EX-AHE.harness.ee-9

        Actions:
        - 'preview': call the resource once and return the price; pays nothing.
        - 'pay': settle the price in RLUSD and retry once with the proof. With
          execute false it stops at the settlement plan; execute true needs a
          confirmation of that plan_digest.
        - 'skill_freshness': whether the referenced agentic-wallet skill changed.
        """
        try:
            if action == "skill_freshness":
                return json.dumps(skill_reference.check_reference_drift())
            if action in ("preview", "pay"):
                request = parse_request(
                    {
                        "resource": resource,
                        "max_amount": max_amount,
                        "method": method,
                        "currency": currency,
                        "chain": chain,
                    }
                )
                return json.dumps(
                    client.fetch_paid(
                        request,
                        action=action,
                        session=state,
                        wallet_ref=wallet_ref,
                        execute=execute,
                        confirmation=confirmation,
                        transport=send,
                    ),
                    default=str,
                )
        except Refusal as exc:
            return json.dumps(refusal_payload(exc))
        return json.dumps({"error": f"Unknown action: {action}"})


def register_x402_resources(mcp: Any) -> None:
    """Serve the referenced agentic-wallet skill as ``skill://x402-agentic-wallet``."""
    from emerald_exchange.x402 import skill_reference

    @mcp.resource("skill://x402-agentic-wallet", mime_type="text/markdown")
    def agentic_wallet_skill() -> str:
        """The referenced agentic-wallet skill, fetched through the governed client."""
        try:
            return skill_reference.resolve_skill()
        except Refusal as exc:
            return json.dumps(refusal_payload(exc))
