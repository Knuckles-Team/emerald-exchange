"""Research record tools: sentiment, geopolitical risk and strategy cards.

CONCEPT:EX-AHE.harness.ee-13. Each action writes one idempotent record through
the governed ``ResearchRecordSink`` (``emerald_exchange.research_sink``). The
tool gathers the source text and the component scores; the engine derives any
fused score, so none is sent.
"""

from __future__ import annotations

import json
from typing import Any

from emerald_exchange.research_sink import get_sink, refusal_payload


async def write_record(kind: str, params: dict[str, Any]) -> dict[str, Any]:
    """Validate one research record and write it through the sink."""
    from medulla.generated.write_back import WriteBackAuthorizationDecision
    from scion_sdk.finance import research_records as rr

    sink = get_sink()
    if sink is None:
        return {"error": "engine_unavailable"}
    models = {
        "debate_round": (rr.DebateRoundRecord, "write_debate_round", "debate_id"),
        "sentiment": (rr.SentimentFusionRecord, "write_sentiment", "subject_listing"),
        "geopolitical_risk": (
            rr.GeopoliticalRiskRecord,
            "write_geopolitical_risk",
            "region",
        ),
        "strategy_card": (rr.StrategyCardRecord, "write_strategy_card", "card_id"),
    }
    model, method, id_field = models[kind]
    body = {
        k: v
        for k, v in params.items()
        if k not in ("authorization", "base_source_version")
    }
    try:
        record = model.model_validate(body)
        authorization = WriteBackAuthorizationDecision.model_validate(
            params.get("authorization") or {}
        )
        attempt = await getattr(sink, method)(
            record,
            authorization=authorization,
            base_source_version=str(params.get("base_source_version", "")),
        )
    except Exception as exc:  # noqa: BLE001 - refusals pass through by code
        return refusal_payload(exc)
    return {
        "record_id": getattr(record, id_field),
        "kind": kind,
        "attempt": attempt.model_dump(mode="json"),
    }


def register_journal_tools(mcp: Any) -> None:
    """Register the research record tool."""

    @mcp.tool(tags=["journal"])
    async def emerald_journal(action: str, params_json: str = "{}") -> str:
        """Finance research records written through the governed sink. CONCEPT:EX-AHE.harness.ee-13

        Actions:
        - 'record_sentiment': params subject_listing, components
          [{source, score in [-1, 1], weight, evidence_ref}], authorization,
          base_source_version.
        - 'record_geopolitical_risk': params region, components (scores in
          [0, 1]), authorization, base_source_version.
        - 'record_strategy_card': params card_id, strategy_spec_ref,
          licence_class, summary, authorization, base_source_version.

        No fused score is sent; the engine derives it. Refusals pass the
        engine or SDK code through; without a configured write path the tool
        returns engine_unavailable.
        """
        try:
            params = json.loads(params_json or "{}")
        except json.JSONDecodeError as exc:
            return json.dumps({"error": f"invalid params_json: {type(exc).__name__}"})
        kind = None
        if action == "record_sentiment":
            kind = "sentiment"
        elif action == "record_geopolitical_risk":
            kind = "geopolitical_risk"
        elif action == "record_strategy_card":
            kind = "strategy_card"
        if kind is None:
            return json.dumps({"error": f"Unknown action: {action}"})
        return json.dumps(await write_record(kind, params))
