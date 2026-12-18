"""The execution stage is one explicit machine and promotion is one guarded step (EMERALD-OPS-R029)."""

from __future__ import annotations

import itertools
from typing import Any, cast

import pytest

from emerald_exchange.risk_guards import (
    STAGE_ORDER,
    GuardRefusal,
    GuardStateStore,
    RiskGuard,
    RiskLimits,
    Stage,
    StageEvent,
    transition_stage,
)

pytestmark = pytest.mark.spec("EMERALD-OPS-R029")

TOKEN = "s3cret-token"
POLICY = {
    "graduation": {
        "paper_to_advisory": {"min_paper_trades": 5},
        "advisory_to_bounded": {"min_approved_advisories": 3},
    }
}
READY = {
    Stage.PAPER: {
        "paper_trades": 9,
        "deflated_sharpe": 1.0,
        "pbo": 0.0,
        "hit_rate": 1.0,
    },
    Stage.ADVISORY: {
        "approved_advisories": 9,
        "live_sharpe": 1.0,
        "max_drawdown_pct": 0.0,
    },
}


@pytest.fixture(autouse=True)
def _token(monkeypatch):
    monkeypatch.setenv("EMERALD_STAGE_APPROVAL_TOKEN", TOKEN)


def _guard(
    stage: Stage = Stage.PAPER, store: GuardStateStore | None = None
) -> RiskGuard:
    return RiskGuard(RiskLimits(stage=stage), store=store)


def test_promotion_is_one_step_with_a_valid_token() -> None:
    guard = _guard()
    assert (
        guard.promote_stage("advisory", TOKEN, READY[Stage.PAPER], POLICY)
        is Stage.ADVISORY
    )
    assert guard.limits.stage is Stage.ADVISORY
    assert guard.limits.require_human_approval_live is True
    top = guard.promote_stage(
        "bounded_autonomous", TOKEN, READY[Stage.ADVISORY], POLICY
    )
    assert top is Stage.BOUNDED_AUTONOMOUS
    assert guard.limits.require_human_approval_live is False


@pytest.mark.parametrize(
    ("start", "target"),
    [
        (Stage.PAPER, "bounded_autonomous"),
        (Stage.PAPER, "paper"),
        (Stage.ADVISORY, "advisory"),
        (Stage.ADVISORY, "paper"),
        (Stage.BOUNDED_AUTONOMOUS, "bounded_autonomous"),
    ],
)
def test_a_skip_is_refused_stage_skip_refused(start: Stage, target: str) -> None:
    guard = _guard(start)
    with pytest.raises(GuardRefusal) as refused:
        guard.promote_stage(target, TOKEN, READY[Stage.PAPER], POLICY)
    assert refused.value.code == "STAGE_SKIP_REFUSED" and guard.limits.stage is start


def test_an_unknown_stage_is_refused() -> None:
    guard = _guard()
    with pytest.raises(GuardRefusal) as refused:
        guard.promote_stage("turbo", TOKEN, READY[Stage.PAPER], POLICY)
    assert refused.value.code == "STAGE_UNKNOWN"
    with pytest.raises(GuardRefusal) as demoted:
        guard.demote_stage("turbo")
    assert demoted.value.code == "STAGE_UNKNOWN"


def test_an_unmet_graduation_is_refused_with_the_unmet_list() -> None:
    guard = _guard()
    with pytest.raises(GuardRefusal) as refused:
        guard.promote_stage("advisory", TOKEN, {"paper_trades": 1}, POLICY)
    assert refused.value.code == "STAGE_GRADUATION_UNMET"
    assert "min_paper_trades" in refused.value.detail["unmet"]
    assert guard.limits.stage is Stage.PAPER


def test_a_missing_token_never_promotes() -> None:
    for token in (None, "", "guess"):
        guard = _guard()
        with pytest.raises(GuardRefusal) as refused:
            guard.promote_stage("advisory", token, READY[Stage.PAPER], POLICY)
        assert refused.value.code == "STAGE_APPROVAL_INVALID"
        assert guard.limits.stage is Stage.PAPER


def test_no_token_configured_means_no_promotion(monkeypatch) -> None:
    monkeypatch.delenv("EMERALD_STAGE_APPROVAL_TOKEN")
    with pytest.raises(GuardRefusal) as refused:
        _guard().promote_stage("advisory", "", READY[Stage.PAPER], POLICY)
    assert refused.value.code == "STAGE_APPROVAL_INVALID"


def test_a_report_for_another_stage_does_not_promote() -> None:
    guard = _guard(Stage.ADVISORY)
    stale = {"stage": "paper", "eligible": True, "unmet": []}
    with pytest.raises(GuardRefusal) as refused:
        transition_stage(
            guard,
            StageEvent.PROMOTE,
            target="bounded_autonomous",
            token=TOKEN,
            report=stale,
        )
    assert refused.value.code == "STAGE_GRADUATION_UNMET"
    with pytest.raises(GuardRefusal):
        transition_stage(
            guard,
            StageEvent.PROMOTE,
            target="bounded_autonomous",
            token=TOKEN,
            report=None,
        )


def test_demote_is_always_allowed() -> None:
    for start, target in itertools.combinations(reversed(STAGE_ORDER), 2):
        guard = _guard(start)
        assert guard.demote_stage(target.value) is target
        assert guard.limits.require_human_approval_live is True
    with pytest.raises(GuardRefusal) as refused:
        _guard(Stage.ADVISORY).demote_stage("bounded_autonomous")
    assert refused.value.code == "STAGE_SKIP_REFUSED"


def test_reset_goes_to_paper_from_any_stage() -> None:
    for start in STAGE_ORDER:
        guard = _guard(start)
        assert guard.reset_stage() is Stage.PAPER
        assert guard.limits.require_human_approval_live is True


def test_an_unknown_stage_in_the_limits_or_the_policy_is_refused_not_coerced() -> None:
    with pytest.raises(GuardRefusal) as refused:
        RiskLimits.from_execution_policy({"stage": "turbo"})
    assert refused.value.code == "STAGE_UNKNOWN"
    with pytest.raises(GuardRefusal) as direct:
        RiskLimits(stage=cast(Any, "turbo"))
    assert direct.value.code == "STAGE_UNKNOWN"
    advisory = RiskLimits.from_execution_policy({"stage": "advisory"})
    assert advisory.stage is Stage.ADVISORY
    assert RiskLimits.from_execution_policy({}).stage is Stage.PAPER


def test_the_stage_survives_a_restart(tmp_path) -> None:
    store = GuardStateStore(tmp_path / "state.json")
    _guard(store=store).promote_stage("advisory", TOKEN, READY[Stage.PAPER], POLICY)
    again = RiskGuard(RiskLimits(), store=GuardStateStore(tmp_path / "state.json"))
    assert again.limits.stage is Stage.ADVISORY


def test_live_order_refused_below_bounded_autonomous() -> None:
    guard = _guard(Stage.ADVISORY)
    guard.limits.require_human_approval_live = False
    refused = guard.pre_trade_check("AAPL", 1, 10.0, 1000.0, 1000.0, is_live=True)
    assert not refused.approved and refused.code == "STAGE_NOT_LIVE"
    top = _guard(Stage.BOUNDED_AUTONOMOUS)
    top.limits.require_human_approval_live = False
    assert top.pre_trade_check("AAPL", 1, 10.0, 1000.0, 1000.0, is_live=True).approved
