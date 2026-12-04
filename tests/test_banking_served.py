"""The banking tool sends each action to its medulla method and nothing else."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_banking import register_banking_tools
from tests import recorded_engine
from tests.test_quant_bindings import _register

pytestmark = pytest.mark.spec("EMERALD-OPS-R013")

REPLIES = {
    "finance.aml_screen": {
        "alert": {
            "rule_id": "r1",
            "rule_version": 2,
            "kind": "threshold",
            "severity": "high",
            "amount_minor": 120,
        }
    },
    "finance.capital_ratios": {
        "cet1_ratio": 0.12,
        "tier1_ratio": 0.13,
        "total_capital_ratio": 0.15,
        "leverage_ratio": 0.06,
        "cet1_meets_minimum": True,
        "total_capital_meets_minimum": True,
        "leverage_meets_minimum": True,
    },
    "finance.expected_loss": 42.5,
    "finance.settlement_chain": [
        {"sequence": 0, "from": "A", "to": "B", "amount_minor": 100},
        {"sequence": 1, "from": "B", "to": "C", "amount_minor": 100},
    ],
}

CALLS = {
    "aml_screen": {
        "rule_id": "r1",
        "version": 2,
        "threshold_minor": 100,
        "amount_minor": 120,
    },
    "capital_ratios": {
        "cet1": 12,
        "at1": 1,
        "tier2": 2,
        "risk_weighted_assets": 100,
        "total_exposure": 200,
    },
    "expected_loss": {"pd": 0.02, "lgd": 0.4, "ead_minor": 5000},
    "settlement_chain": {
        "origin": "A",
        "correspondents": ["B"],
        "beneficiary": "C",
        "amount_minor": 100,
    },
}


def test_each_action_reaches_its_engine_method(monkeypatch):
    engine = recorded_engine.install(monkeypatch, REPLIES)
    banking = _register(register_banking_tools)["emerald_banking"]
    out = {
        action: json.loads(banking(action=action, params_json=json.dumps(params)))
        for action, params in CALLS.items()
    }
    assert out["aml_screen"]["alert"]["severity"] == "high"
    assert out["capital_ratios"]["cet1_ratio"] == 0.12
    assert out["expected_loss"] == {"expected_loss": 42.5}
    assert [leg["from"] for leg in out["settlement_chain"]["legs"]] == ["A", "B"]
    assert engine.paths() == [f"finance.{action}" for action in CALLS]


def test_refusals_carry_codes_and_no_local_value(monkeypatch):
    banking = _register(register_banking_tools)["emerald_banking"]
    recorded_engine.uninstall(monkeypatch)
    params = json.dumps(CALLS["expected_loss"])
    assert (
        json.loads(banking(action="expected_loss", params_json=params))["error"]
        == "engine_unavailable"
    )

    recorded_engine.install(
        monkeypatch,
        {"finance.expected_loss": RuntimeError("KERNEL_INPUT_INVALID: pd")},
    )
    assert json.loads(banking(action="expected_loss", params_json=params)) == {
        "error": "KERNEL_INPUT_INVALID"
    }
    bad = json.dumps({**CALLS["expected_loss"], "pd": float("nan")})
    assert "error" in json.loads(banking(action="expected_loss", params_json=bad))
