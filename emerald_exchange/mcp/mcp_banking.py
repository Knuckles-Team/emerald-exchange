"""Banking kernel tool: AML screens, capital ratios, expected loss, settlement.

Every figure is computed by medulla; this tool holds no formula and no
threshold (CONCEPT:EX-AHE.harness.ee-20).
"""

from __future__ import annotations

import json
from typing import Any


def register_banking_tools(mcp: Any) -> None:
    """Register the banking kernel tool."""

    @mcp.tool(tags=["banking"])
    def emerald_banking(action: str, params_json: str = "{}") -> str:
        """Banking kernels run by medulla. CONCEPT:EX-AHE.harness.ee-20

        Actions:
        - 'aml_screen': params rule_id, version, threshold_minor, amount_minor.
        - 'capital_ratios': params cet1, at1, tier2, risk_weighted_assets,
          total_exposure (minor units).
        - 'expected_loss': params pd, lgd, ead_minor.
        - 'settlement_chain': params origin, correspondents, beneficiary,
          amount_minor.

        An unreachable engine returns engine_unavailable; engine codes pass
        through.
        """
        try:
            params = json.loads(params_json or "{}")
        except json.JSONDecodeError as exc:
            return json.dumps({"error": f"invalid params_json: {type(exc).__name__}"})
        from emerald_exchange import analyses

        try:
            if action == "aml_screen":
                return json.dumps(analyses.aml_screen(**params))
            if action == "capital_ratios":
                return json.dumps(analyses.capital_ratios(**params))
            if action == "expected_loss":
                return json.dumps(analyses.expected_loss(**params))
            if action == "settlement_chain":
                return json.dumps(analyses.settlement_chain(**params))
        except TypeError as exc:
            return json.dumps({"error": f"invalid params: {type(exc).__name__}"})
        return json.dumps({"error": f"Unknown action: {action}"})
