"""The stage that acts without a person needs the owner's approval on record."""

from __future__ import annotations

import json
import sys

import pytest

from emerald_exchange import live_gate
from emerald_exchange._cfg import Refusal
from emerald_exchange.risk_guards import RiskGuard, RiskLimits, limits_from_settings

pytestmark = pytest.mark.spec("EMERALD-OPS-R036")

WITHOUT_A_PERSON = [
    {"stage": "bounded_autonomous"},
    {"stage": "bounded_autonomous", "stage_approval": "EMERALD-OPS-R999"},
    {"stage": "paper", "require_human_approval_live": False},
    {"stage": "advisory", "require_human_approval_live": 0},
]


@pytest.mark.parametrize("limits", WITHOUT_A_PERSON)
def test_the_server_does_not_start_without_the_owner_approval(
    limits, tmp_path, monkeypatch
):
    from scion_sdk import paths

    from emerald_exchange.mcp_server import get_mcp_instance

    (tmp_path / "config.json").write_text(
        json.dumps({"trading": {"risk_limits": limits}})
    )
    monkeypatch.setattr(paths, "config_dir", lambda: tmp_path)
    monkeypatch.setattr(sys, "argv", ["emerald-exchange-mcp", "--transport", "stdio"])
    with pytest.raises(Refusal) as refused:
        get_mcp_instance()
    assert refused.value.code == "OWNER_APPROVAL_MISSING"
    assert "stage_approval" in str(refused.value)
    assert "AUTONOMY_APPROVAL_ROWS" in str(refused.value)


def test_only_a_listed_row_that_the_settings_name_opens_the_stage(monkeypatch):
    assert live_gate.AUTONOMY_APPROVAL_ROWS == ()
    monkeypatch.setattr(live_gate, "AUTONOMY_APPROVAL_ROWS", ("APPROVED-ROW",))
    with pytest.raises(Refusal, match="OWNER_APPROVAL_MISSING"):
        limits_from_settings({"stage": "bounded_autonomous"})
    limits = limits_from_settings(
        {"stage": "bounded_autonomous", "stage_approval": "APPROVED-ROW"}
    )
    live = RiskGuard(limits).pre_trade_check("X", 1, 1.0, 1000, 1000, is_live=True)
    assert not live.approved and live.reason.startswith("LIVE_CLOSED")


def test_the_stages_with_a_person_start_and_an_unknown_stage_does_not():
    assert limits_from_settings({}) == RiskLimits()
    assert limits_from_settings({"stage": "advisory"}).stage == "advisory"
    with pytest.raises(Refusal, match="EXECUTION_STAGE_UNKNOWN"):
        limits_from_settings({"stage": "autonomous"})


def test_a_token_alone_does_not_promote_to_the_stage(monkeypatch):
    monkeypatch.setenv("EMERALD_STAGE_APPROVAL_TOKEN", "token-of-this-test")
    guard = RiskGuard(RiskLimits(stage="advisory"))
    assert not guard.approve_stage("bounded_autonomous", "token-of-this-test")
    assert guard.limits.stage == "advisory"
    assert guard.limits.require_human_approval_live is True
