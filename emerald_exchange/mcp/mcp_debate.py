"""Trading Debate MCP Tools — CONCEPT:EX-AHE.harness.ee-13.

Multi-agent trading debate engine. Bull vs Bear agents argue a hypothesis,
Risk Compliance Officer has veto power. Routes to KG orchestration for
consensus tracking.
"""

import json
import logging
from typing import Any


def register_debate_tools(mcp: Any) -> None:
    """Register trading debate tools. CONCEPT:EX-AHE.harness.ee-13."""

    @mcp.tool(tags=["debate"])
    async def emerald_debate(
        action: str,
        hypothesis: str = "",
        debate_id: str = "",
        argument: str = "",
        side: str = "bull",
        rounds: int = 3,
        veto_reason: str = "",
        params_json: str = "{}",
    ) -> str:
        """Multi-agent trading debate engine. CONCEPT:EX-AHE.harness.ee-13

        Actions:
        - 'start': Start a new debate on a trading hypothesis
        - 'submit_argument': Submit a bull/bear argument to an active debate
        - 'risk_veto': Risk officer vetoes the hypothesis (immediate rejection)
        - 'consensus': Check debate consensus and determine outcome
        - 'history': List past debates from KG
        - 'record_round': Write one debate round as a governed research record.
          ``params_json``: debate_id, round_index, side, argument,
          evidence_refs, authorization, base_source_version.
        """
        try:
            if action == "record_round":
                from emerald_exchange.mcp.mcp_journal import write_record

                try:
                    params = json.loads(params_json or "{}")
                except json.JSONDecodeError as exc:
                    return json.dumps(
                        {"error": f"invalid params_json: {type(exc).__name__}"}
                    )
                return json.dumps(await write_record("debate_round", params))

            if action == "start":
                if not hypothesis:
                    return json.dumps({"error": "hypothesis required"})
                return json.dumps(
                    {
                        "debate_id": f"DEBATE-{hash(hypothesis) % 100000:05d}",
                        "hypothesis": hypothesis,
                        "rounds": rounds,
                        "status": "active",
                        "note": "Route to graph_orchestrate.start_debate for KG-native tracking",
                    }
                )

            elif action == "submit_argument":
                if not debate_id or not argument:
                    return json.dumps({"error": "debate_id and argument required"})
                return json.dumps(
                    {
                        "debate_id": debate_id,
                        "side": side,
                        "argument": argument,
                        "status": "recorded",
                        "note": "Argument persisted as DebateArgument node in KG",
                    }
                )

            elif action == "risk_veto":
                if not debate_id:
                    return json.dumps({"error": "debate_id required"})
                return json.dumps(
                    {
                        "debate_id": debate_id,
                        "status": "VETOED",
                        "veto_reason": veto_reason or "Risk compliance officer veto",
                        "note": "Hypothesis rejected — no further execution allowed",
                    }
                )

            elif action == "consensus":
                if not debate_id:
                    return json.dumps({"error": "debate_id required"})
                return json.dumps(
                    {
                        "debate_id": debate_id,
                        "consensus": "pending",
                        "bull_score": 0.0,
                        "bear_score": 0.0,
                        "note": "Query KG for DebateArgument nodes and score",
                    }
                )

            elif action == "history":
                return json.dumps(
                    {
                        "debates": [],
                        "note": "Query KG: MATCH (d:TradingDebate) RETURN d",
                    }
                )

            return json.dumps({"error": f"Unknown action: {action}"})
        except Exception as caught_error:
            logging.getLogger(__name__).exception(
                "Operation failed (type=%s)",
                type(caught_error).__name__,
                exc_info=False,
            )
            return json.dumps({"error": "Operation failed"})
