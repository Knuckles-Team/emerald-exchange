"""The debate and card tools write through the governed research sink."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

import pytest

from emerald_exchange import research_sink
from emerald_exchange.mcp.mcp_debate import register_debate_tools
from emerald_exchange.mcp.mcp_journal import register_journal_tools
from tests.test_quant_bindings import _register

pytestmark = pytest.mark.spec("EMERALD-OPS-R010")

AUTH = {"mode": "none"}


class _Sink:
    """A recorded sink: stores every record it is given."""

    def __init__(self, refuse_with: Exception | None = None) -> None:
        self.records: list[tuple[str, object]] = []
        self.refuse_with = refuse_with

    async def _write(self, kind, record, **_):
        if self.refuse_with:
            raise self.refuse_with
        self.records.append((kind, record))
        return SimpleNamespace(model_dump=lambda mode="json": {"effect": "applied"})

    async def write_sentiment(self, record, **kw):
        return await self._write("sentiment", record, **kw)

    async def write_geopolitical_risk(self, record, **kw):
        return await self._write("geopolitical_risk", record, **kw)

    async def write_strategy_card(self, record, **kw):
        return await self._write("strategy_card", record, **kw)

    async def write_debate_round(self, record, **kw):
        return await self._write("debate_round", record, **kw)


@pytest.fixture(autouse=True)
def _auth(monkeypatch):
    from medulla.generated import write_back

    monkeypatch.setattr(
        write_back.WriteBackAuthorizationDecision,
        "model_validate",
        classmethod(lambda cls, value: value),
    )
    yield
    research_sink.configure_sink(None)


def _run(tool, **kwargs):
    return json.loads(asyncio.run(tool(**kwargs)))


def test_debate_and_card_tools_write_through_the_sink():
    sink = _Sink()
    research_sink.configure_sink(lambda: sink)
    journal = _register(register_journal_tools)["emerald_journal"]
    debate = _register(register_debate_tools)["emerald_debate"]

    comp = {"source": "wire", "score": 0.4, "weight": 1.0, "evidenceRef": "e1"}
    out = _run(
        journal,
        action="record_sentiment",
        params_json=json.dumps(
            {
                "subjectListing": "XNAS:ABC",
                "components": [comp],
                "authorization": AUTH,
                "base_source_version": "v1",
            }
        ),
    )
    assert out["record_id"] == "XNAS:ABC" and out["attempt"] == {"effect": "applied"}

    risk = _run(
        journal,
        action="record_geopolitical_risk",
        params_json=json.dumps(
            {
                "region": "EU",
                "components": [{**comp, "score": 0.3}],
                "authorization": AUTH,
            }
        ),
    )
    assert risk["record_id"] == "EU"
    card = _run(
        journal,
        action="record_strategy_card",
        params_json=json.dumps(
            {
                "cardId": "c1",
                "strategySpecRef": "spec:1",
                "licenceClass": "open",
                "summary": "s",
                "authorization": AUTH,
            }
        ),
    )
    assert card["record_id"] == "c1"
    rnd = _run(
        debate,
        action="record_round",
        params_json=json.dumps(
            {
                "debateId": "d1",
                "roundIndex": 0,
                "side": "bull",
                "argument": "a",
                "evidenceRefs": ["e1"],
                "authorization": AUTH,
            }
        ),
    )
    assert rnd["record_id"] == "d1"
    assert [kind for kind, _ in sink.records] == [
        "sentiment",
        "geopolitical_risk",
        "strategy_card",
        "debate_round",
    ]


def test_missing_scores_and_sink_refusals_write_nothing():
    sink = _Sink()
    research_sink.configure_sink(lambda: sink)
    journal = _register(register_journal_tools)["emerald_journal"]
    bad = _run(
        journal,
        action="record_sentiment",
        params_json=json.dumps({"subjectListing": "X", "components": []}),
    )
    assert "error" in bad and not sink.records

    out_of_range = {"source": "w", "score": 3.0, "weight": 1.0, "evidenceRef": "e"}
    refused = _run(
        journal,
        action="record_sentiment",
        params_json=json.dumps({"subjectListing": "X", "components": [out_of_range]}),
    )
    assert refused["error"] == "SCORE_RANGE_INVALID" and not sink.records

    research_sink.configure_sink(
        lambda: _Sink(refuse_with=RuntimeError("SCORE_EVIDENCE_MISSING: no evidence"))
    )
    comp = {"source": "w", "score": 0.1, "weight": 1.0, "evidenceRef": "e"}
    sink_refusal = _run(
        journal,
        action="record_sentiment",
        params_json=json.dumps(
            {"subjectListing": "X", "components": [comp], "authorization": AUTH}
        ),
    )
    assert sink_refusal == {"error": "SCORE_EVIDENCE_MISSING"}

    research_sink.configure_sink(None)
    assert _run(journal, action="record_sentiment") == {"error": "engine_unavailable"}
