"""Pattern, attribution, distribution-shift and sizing actions reach medulla."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.backends import OHLCV
from emerald_exchange.mcp.mcp_risk import register_risk_tools
from emerald_exchange.mcp.mcp_signals import register_signal_tools
from emerald_exchange.risk_guards import RiskGuard
from tests import recorded_engine
from tests.test_quant_bindings import _register


class _RecordedVenue:
    """A venue that returns one recorded set of bars and records every call."""

    name = "paper"
    mode = "paper"

    def __init__(self) -> None:
        self.calls: list[str] = []

    def get_historical(self, symbol, period="1y", interval="1d"):
        self.calls.append("get_historical")
        return [
            OHLCV("t0", 10.0, 12.0, 9.0, 11.0, 5.0),
            OHLCV("t1", 11.0, 11.5, 10.5, 10.9, 6.0),
        ]


PATTERNS = [{"index": 1, "kind": "doji", "strength": 0.4}]
ATTRIBUTION = {
    "groups": [
        {"group": "tech", "allocation": 0.1, "selection": 0.2, "interaction": 0.0}
    ],
    "allocation": 0.1,
    "selection": 0.2,
    "interaction": 0.0,
    "active_return": 0.3,
}


@pytest.mark.spec("EMERALD-OPS-R009")
def test_signal_actions_reach_engine_methods(monkeypatch):
    engine = recorded_engine.install(
        monkeypatch,
        {
            "finance.pattern_classify": PATTERNS,
            "finance.profit_attribution": ATTRIBUTION,
        },
    )
    venue = _RecordedVenue()
    signals = _register(register_signal_tools, venue)["emerald_signals"]

    patterns = json.loads(signals(action="pattern_classify", ticker="ABC"))
    assert patterns == {"patterns": PATTERNS}
    sent = engine.calls[0][1]
    assert sent["open"] == [10.0, 11.0] and sent["close"] == [11.0, 10.9]
    assert venue.calls == ["get_historical"]

    groups = [{"group": "tech", "w_p": 0.5, "w_b": 0.4, "r_p": 0.1, "r_b": 0.08}]
    out = json.loads(
        signals(
            action="profit_attribution", signals_json=json.dumps({"groups": groups})
        )
    )
    assert out["active_return"] == 0.3
    assert engine.paths() == ["finance.pattern_classify", "finance.profit_attribution"]


@pytest.mark.spec("EMERALD-OPS-R009")
def test_signal_actions_refuse_without_an_engine(monkeypatch):
    recorded_engine.uninstall(monkeypatch)
    signals = _register(register_signal_tools, _RecordedVenue())["emerald_signals"]
    for action in ("pattern_classify", "profit_attribution", "distribution_shift"):
        out = json.loads(signals(action=action, ticker="ABC"))
        assert out["error"] == "engine_unavailable"


@pytest.mark.spec("EMERALD-OPS-R011")
def test_kelly_action_returns_engine_value_and_refuses_without_engine(monkeypatch):
    engine = recorded_engine.install(monkeypatch, {"finance.position_size": 0.0125})
    risk = _register(register_risk_tools, _RecordedVenue(), RiskGuard())["emerald_risk"]
    out = json.loads(risk(action="kelly", win_rate=0.6, win_loss_ratio=2.0))
    assert out["kelly_fraction"] == 0.0125
    assert out["max_risk"] == 0.02
    assert engine.calls[0][1]["accuracy"] == 0.6
    assert engine.calls[0][1]["max_risk"] == 0.02

    recorded_engine.install(
        monkeypatch, {"finance.position_size": RuntimeError("SIZING_INPUT_INVALID: x")}
    )
    bad = json.loads(risk(action="kelly", win_rate=1.4, win_loss_ratio=2.0))
    assert bad == {"error": "SIZING_INPUT_INVALID"}

    recorded_engine.uninstall(monkeypatch)
    assert json.loads(risk(action="kelly"))["error"] == "engine_unavailable"
    assert not hasattr(RiskGuard, "kelly_criterion")


@pytest.mark.spec("EMERALD-OPS-R012")
def test_shift_action_reaches_engine_method(monkeypatch):
    engine = recorded_engine.install(
        monkeypatch,
        {
            "finance.distribution_shift": {
                "statistic": 0.3,
                "p_value": 0.01,
                "shifted": True,
            }
        },
    )
    signals = _register(register_signal_tools, _RecordedVenue())["emerald_signals"]
    payload = json.dumps({"historical": [0.1, 0.2], "recent": [0.5, 0.6]})
    out = json.loads(signals(action="distribution_shift", signals_json=payload))
    assert out == {"statistic": 0.3, "p_value": 0.01, "shifted": True}
    assert engine.calls[0][1]["threshold"] == 0.1

    recorded_engine.install(
        monkeypatch,
        {"finance.distribution_shift": RuntimeError("SHIFT_SAMPLE_EMPTY: empty")},
    )
    refused = json.loads(signals(action="distribution_shift", signals_json=payload))
    assert refused == {"error": "SHIFT_SAMPLE_EMPTY"}
