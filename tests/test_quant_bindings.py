"""Retired medulla kernels are bound to numeric.evaluate with a served op."""

from __future__ import annotations

import inspect
import json
import re
from importlib.resources import files

import pytest
from medulla.client import NumericClient

from emerald_exchange import _engine
from tests import recorded_engine

pytestmark = pytest.mark.spec("EMERALD-OPS-R007")

#: The kernels MEDULLA-FINANCE-PRIMITIVES-R002 moved behind NumericEvaluate.
KERNEL_OPS = {
    "RegimeAnalysis": "regime_hmm",
    "HedgeBetaAnalysis": "kalman_beta",
    "SpreadStationarityAnalysis": "adf",
    "MeanReversionCalibrationAnalysis": "ou_calibrate",
    "MeanReversionThresholdAnalysis": "ou_thresholds",
    "ForecastCalibrationAnalysis": "brier",
    "DeflatedSharpeAnalysis": "deflated_sharpe",
    "CrossValidationSplitAnalysis": "purged_cpcv",
    "BacktestOverfitAnalysis": "probability_of_backtest_overfit",
}


def _bindings() -> dict[str, tuple[str, str | None]]:
    from pyoxigraph import RdfFormat, Store

    store = Store()
    store.load(
        files("emerald_exchange.ontology").joinpath("quant.ttl").read_bytes(),
        format=RdfFormat.TURTLE,
    )
    vocab = _engine.QUANT_VOCABULARY
    rows = store.query(
        f"SELECT ?a ?m ?o WHERE {{ ?a <{vocab}appliesAlgorithm> ?g . "
        f"?g <{vocab}servedBy> ?m . OPTIONAL {{ ?g <{vocab}servedOp> ?o }} }}"
    )
    return {
        row["a"].value.removeprefix(vocab): (
            row["m"].value,
            None if row["o"] is None else row["o"].value,
        )
        for row in rows
    }


def test_every_kernel_binding_uses_numeric_evaluate(monkeypatch):
    bindings = _bindings()
    for analysis, op in KERNEL_OPS.items():
        assert bindings[analysis] == ("numeric.evaluate", op), analysis
        assert inspect.iscoroutinefunction(getattr(NumericClient, op)), op
    text = files("emerald_exchange.ontology").joinpath("quant.ttl").read_text()
    for retired in re.findall(r'servedBy "finance\.(\w+)"', text):
        assert retired not in {
            "kalman_beta",
            "adf_test",
            "ou_calibrate",
            "ou_optimal_thresholds",
            "brier_score",
            "deflated_sharpe",
            "purged_cpcv",
            "detect_regimes",
            "probability_backtest_overfit",
        }

    engine = recorded_engine.install(
        monkeypatch,
        {
            "numeric.evaluate:adf": {"statistic": -3.1, "stationary": True},
            "numeric.evaluate:ou_calibrate": {
                "theta": 0.5,
                "mu": 0.0,
                "sigma": 0.2,
                "sigma_eq": 0.2,
            },
            "numeric.evaluate:ou_thresholds": {"entry": 0.4, "exit": 0.0},
        },
    )
    from emerald_exchange.mcp.mcp_statarb import register_statarb_tools

    tools = _register(register_statarb_tools)
    out = json.loads(
        tools["emerald_statarb"](
            action="ou_signal", params_json=json.dumps({"spread": [1.0, 0.5, 0.2]})
        )
    )
    assert out["adf"]["stationary"] is True
    assert out["thresholds"] == {"entry": 0.4, "exit": 0.0}
    assert engine.paths() == [
        "numeric.evaluate:adf",
        "numeric.evaluate:ou_calibrate",
        "numeric.evaluate:ou_thresholds",
    ]


def test_unserved_analysis_still_returns_the_engine_error(monkeypatch):
    recorded_engine.uninstall(monkeypatch)
    from emerald_exchange.mcp.mcp_statarb import register_statarb_tools

    tools = _register(register_statarb_tools)
    out = json.loads(
        tools["emerald_statarb"](
            action="ou_signal", params_json=json.dumps({"spread": [1.0, 0.5]})
        )
    )
    assert out == {"error": _engine.ENGINE_REQUIRED_ERR}


def _register(registrar, *args):
    """Collect the plain functions a registrar would serve."""

    class Scratch:
        def __init__(self) -> None:
            self.tools: dict = {}

        def tool(self, *a, **k):
            def deco(fn):
                self.tools[fn.__name__] = fn
                return fn

            return deco

        def resource(self, *a, **k):
            return lambda fn: fn

    scratch = Scratch()
    registrar(scratch, *args)
    return scratch.tools
