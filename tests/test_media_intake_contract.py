"""EMERALD-MEDIA-R001: media intake separates source from claim, and an
UNMAPPED rule can never drive a recommendation.

The capture-log fixture is the intake contract (media-downloader's
``media-watch`` owns capture); the served ``emerald_strategy`` tool is
driven through the packaged rule links plus a fixture sealed
``BacktestRun`` for the promotion gate.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from emerald_exchange import strategy_links
from emerald_exchange.mcp import mcp_strategy

pytestmark = pytest.mark.spec("EMERALD-MEDIA-R001")

CAPTURE_LOG = Path(__file__).parent / "fixtures" / "media" / "capture_log.json"

DESIGNATED_URLS = {
    "https://www.investopedia.com/terms/d/dollarcostaveraging.asp",
    "https://youtube.com/shorts/aa4j13o1gWk",
    "https://youtube.com/watch?v=wENEfGzuRVA",
    "https://youtube.com/watch?v=mQS1tCQUiAM",
    "https://www.youtube.com/watch?v=W15yaLU--KA",
}

STATEMENT_LABELS = {
    "source_demonstrated",
    "source_claim",
    "editor_inference",
    "verified",
}

# A sealed BacktestRun in the shape MEDULLA-FINANCE-PRIMITIVES-R008 seals:
# purged CPCV, deflated Sharpe, PBO, transaction costs, versioned evidence.
SEALED_RUN = {
    "digest": "0123456789abcdef" * 4,
    "informational_only": True,
    "validation": {
        "cpcv_min_train": 10,
        "cpcv_splits": 6,
        "deflated_sharpe": 0.4,
        "observed_sharpe": 0.6,
        "probability_backtest_overfit": 0.2,
    },
    "draft": {
        "costs": {"fee_bps": 5, "slippage_bps": 2},
        "data_revisions": ["rev-2026-12-01"],
        "returns": [0.01, -0.004, 0.02, 0.015],
        "strategy": "dca-fixed-amount",
    },
}


def _served_tool():
    """Register the strategy tools against a capture stub, as the suite does."""
    captured = {}

    class _MCP:
        def tool(self, *args, **kwargs):
            def deco(fn):
                captured[fn.__name__] = fn
                return fn

            return deco

    mcp_strategy.register_strategy_tools(_MCP())
    return captured["emerald_strategy"]


def test_capture_log_separates_source_and_claim():
    """L2: the capture log records the designated sources and never merges
    what a source demonstrates with what it asserts."""
    log = json.loads(CAPTURE_LOG.read_text(encoding="utf-8"))

    assert {capture["url"] for capture in log["captures"]} == DESIGNATED_URLS
    assert log["caption_language"] == "en"
    assert log["caption_language_wildcard"] is False

    labels_seen = set()
    for capture in log["captures"]:
        assert capture["captured_at"], "every capture records its capture time"
        state = capture["state"]
        statements = capture["statements"]
        assert statements, "every capture carries its statements"
        for statement in statements:
            assert statement["label"] in STATEMENT_LABELS
            labels_seen.add(statement["label"])
            if statement["label"] == "source_demonstrated":
                assert statement["timecode"], (
                    "a demonstrated statement is time-coded evidence"
                )
        observed = (
            state.get("captions") == "available" or state.get("frames") == "available"
        )
        if not observed:
            assert not any(
                statement["label"] == "source_demonstrated" for statement in statements
            ), "missing caption and frame evidence demonstrates nothing"

    assert "source_demonstrated" in labels_seen
    assert "source_claim" in labels_seen


def test_unmapped_rule_cannot_drive_recommendation(monkeypatch):
    """L3: the served tool refuses an UNMAPPED rule with STRATEGY_UNMAPPED
    and a rule without a sealed BacktestRun with STRATEGY_UNVALIDATED."""
    tool = _served_tool()

    links = strategy_links.load_rule_links()
    assert links["dca-fixed-amount"]["strategy_spec_id"] != strategy_links.UNMAPPED
    assert links["dca-by-shares"]["strategy_spec_id"] == strategy_links.UNMAPPED
    assert links["value-averaging"]["strategy_spec_id"] == strategy_links.UNMAPPED

    out = json.loads(tool(action="backtest", strategy_id="dca-by-shares"))
    assert out["error"] == strategy_links.STRATEGY_UNMAPPED

    out = json.loads(tool(action="promote", strategy_id="dca-by-shares"))
    assert out["error"] == strategy_links.STRATEGY_UNMAPPED

    out = json.loads(tool(action="promote", strategy_id="not-a-curated-rule"))
    assert out["error"] == strategy_links.STRATEGY_UNMAPPED

    out = json.loads(tool(action="promote", strategy_id="dca-fixed-amount"))
    assert out["error"] == strategy_links.STRATEGY_UNVALIDATED

    sealed = dict(links["dca-fixed-amount"])
    sealed["backtest_run"] = SEALED_RUN
    strategy_links.require_mapped_strategy(sealed, require_sealed_run=True)

    monkeypatch.setattr(
        strategy_links,
        "load_rule_links",
        lambda skills_root=None: {"dca-fixed-amount": sealed},
    )
    out = json.loads(tool(action="promote", strategy_id="dca-fixed-amount"))
    assert "error" not in out
    assert out["strategy_id"] == "dca-fixed-amount"
