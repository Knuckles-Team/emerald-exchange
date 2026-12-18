"""Risk Guards — CONCEPT:EX-AHE.harness.ee-6 / OS-5.1

Pre-trade risk validation, circuit breakers, and kill switch.
All P0 controls for live trading safety.
"""

import hmac
import json
import logging
import os
import tempfile
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from emerald_exchange._engine import run_analysis

logger = logging.getLogger(__name__)


class Stage(StrEnum):
    """The execution stage, in promotion order (EMERALD-OPS-R029). Paper-first is the default."""

    PAPER = "paper"
    ADVISORY = "advisory"
    BOUNDED_AUTONOMOUS = "bounded_autonomous"


class StageEvent(StrEnum):
    PROMOTE = "promote"
    DEMOTE = "demote"
    RESET = "reset"


class HaltState(StrEnum):
    """Whether trading is on (EMERALD-OPS-R030)."""

    ACTIVE = "active"
    HALTED = "halted"


class HaltEvent(StrEnum):
    HALT = "halt"
    RESUME = "resume"


#: The stages in promotion order; the index is the step.
STAGE_ORDER = (Stage.PAPER, Stage.ADVISORY, Stage.BOUNDED_AUTONOMOUS)
EXECUTION_STAGES = tuple(stage.value for stage in STAGE_ORDER)
HALT_SOURCES = ("manual", "drawdown", "daily_loss", "payment_breaker", "xrpl")


class GuardRefusal(Exception):
    """A typed refusal of the stage or halt machine; ``code`` and ``detail`` go to the caller."""

    def __init__(self, code: str, message: str, **detail: Any) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.detail = detail


class GuardStateStore:
    """The persisted guard state: the execution stage and the halt record.

    With a ``path`` the state survives a restart (written whole, then renamed into place); with
    none it lives for the process, which is for a guard nothing serves.
    """

    def __init__(self, path: str | os.PathLike[str] | None = None) -> None:
        self.path = Path(path) if path else None
        self._memory: dict[str, Any] = {}

    def load(self) -> dict[str, Any]:
        if self.path is None:
            return dict(self._memory)
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def save(self, state: dict[str, Any]) -> None:
        if self.path is None:
            self._memory = dict(state)
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle, name = tempfile.mkstemp(dir=self.path.parent, prefix=".guard-state-")
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            json.dump(state, out)
        os.replace(name, self.path)


def _approval_valid(token: str | None) -> bool:
    """Whether ``token`` is the human approval token the environment holds (never the agent's)."""
    expected = os.getenv("EMERALD_STAGE_APPROVAL_TOKEN", "")
    return bool(expected and token and hmac.compare_digest(token, expected))


_DEFAULT_POLICY_PATH = Path(__file__).parent / "data" / "execution_policy.json"


@dataclass
class RiskLimits:
    """Configurable risk limits from config.json trading.risk_limits."""

    max_position_pct: float = 0.02  # Kelly capped at 2%
    max_portfolio_drawdown_pct: float = 0.10  # 10% max drawdown
    max_daily_loss_pct: float = 0.03  # 3% daily loss limit
    regime_shift_halt: bool = True
    require_human_approval_live: bool = True
    # Staged execution gating (CONCEPT:EX-AHE.harness.bounded-autonomous-allows-small). Paper-first by default; only
    # ``bounded_autonomous`` may submit live, and only within these caps.
    stage: Stage = Stage.PAPER
    max_notional_per_trade: float = 0.0  # 0 ⇒ unset (no per-trade cap beyond pct)
    max_daily_notional: float = 0.0
    require_human_above: float = 0.0  # bounded-auto orders above this need approval
    prediction_market_cost_thresholds: dict[str, float] = field(
        default_factory=lambda: {"polymarket": 0.08, "kalshi": 0.08}
    )

    def __post_init__(self) -> None:
        try:
            self.stage = Stage(self.stage)
        except ValueError:
            # A stage no machine state names is the reset edge: paper.
            logger.warning("unknown execution stage in the limits; forcing 'paper'")
            self.stage = Stage.PAPER

    @classmethod
    def from_execution_policy(cls, policy: dict[str, Any]) -> "RiskLimits":
        """Build limits from an execution-policy dict (see execution_policy.json).

        ``paper``/``advisory`` keep ``require_human_approval_live=True`` so live
        orders are blocked; ``bounded_autonomous`` sets it False and relies on the
        notional caps. Stage promotion is a human action — never inferred here.
        """
        try:
            stage = Stage(str(policy.get("stage", "paper")))
        except ValueError:
            # The policy names no known stage: the reset edge of the machine.
            logger.warning("unknown execution stage in the policy; forcing 'paper'")
            stage = Stage.PAPER
        caps = policy.get("bounded_autonomous", {}) or {}
        return cls(
            stage=stage,
            require_human_approval_live=(stage is not Stage.BOUNDED_AUTONOMOUS),
            max_notional_per_trade=float(caps.get("max_notional_per_trade", 0.0)),
            max_daily_notional=float(caps.get("max_daily_notional", 0.0)),
            require_human_above=float(caps.get("require_human_above", 0.0)),
        )


def load_execution_policy(path: str | os.PathLike | None = None) -> dict[str, Any]:
    """Load the execution policy JSON (CONCEPT:EX-AHE.harness.bounded-autonomous-allows-small), defaulting to paper.

    Returns ``{"stage": "paper", ...}`` when the file is absent or malformed, so
    the system fails safe to paper trading rather than to an open stage.
    """
    p = Path(path) if path else _DEFAULT_POLICY_PATH
    try:
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:  # fail safe to paper
        logger.warning("Operation failed: error_type=%s", type(exc).__name__)
    return {"stage": "paper"}


@dataclass
class RiskCheckResult:
    approved: bool
    reason: str
    adjusted_qty: float = 0.0
    risk_score: float = 0.0  # 0.0 = safe, 1.0 = max risk
    code: str = ""  # a typed refusal code: TRADING_HALTED, STAGE_NOT_LIVE, ...


class RiskGuard:
    """Pre-trade and runtime risk validation engine. CONCEPT:EX-AHE.harness.ee-6."""

    def __init__(
        self, limits: RiskLimits | None = None, store: GuardStateStore | None = None
    ):
        self.limits = limits or RiskLimits()
        self._store = store or GuardStateStore()
        self._daily_pnl: float = 0.0
        self._peak_equity: float = 0.0
        self._halt: dict[str, str] = {
            "state": HaltState.ACTIVE,
            "source": "",
            "reason": "",
        }
        #: the latest reading of each breaker: True while it reads breached
        self._breached: dict[str, bool] = {}
        self._restore()

    def _restore(self) -> None:
        """Take the persisted state back; an unreadable record changes nothing."""
        saved = self._store.load()
        try:
            self.limits.stage = Stage(saved["stage"])
            self.limits.require_human_approval_live = (
                self.limits.stage is not Stage.BOUNDED_AUTONOMOUS
            )
        except (KeyError, ValueError):
            pass
        held = saved.get("halt")
        if isinstance(held, dict) and held.get("state") in tuple(HaltState):
            self._halt = {
                k: str(held.get(k, "")) for k in ("state", "source", "reason")
            }

    def _persist(self) -> None:
        self._store.save({"stage": str(self.limits.stage), "halt": dict(self._halt)})

    @property
    def is_halted(self) -> bool:
        return self._halt["state"] == HaltState.HALTED

    def halt(self, reason: str = "Manual kill switch", source: str = "manual") -> None:
        """Emergency kill switch: the ``halt`` event of the halt machine."""
        transition_halt(self, HaltEvent.HALT, reason=reason, source=source)

    def resume(self, approval: str | None = None) -> None:
        """Lift the halt: the ``resume`` event, which needs the human approval."""
        transition_halt(self, HaltEvent.RESUME, approval=approval)

    def promote_stage(
        self,
        new_stage: str,
        token: str | None,
        metrics: dict[str, Any],
        policy: dict[str, Any] | None = None,
    ) -> Stage:
        """One step up the stages: needs the human token and an eligible graduation report."""
        report = self.evaluate_graduation(metrics, policy)
        return transition_stage(
            self, StageEvent.PROMOTE, target=new_stage, token=token, report=report
        )

    def demote_stage(self, new_stage: str) -> Stage:
        """To a lower stage; always allowed, and live orders need a human again."""
        return transition_stage(self, StageEvent.DEMOTE, target=new_stage)

    def reset_stage(self) -> Stage:
        """Back to ``paper``, as when the policy is absent or malformed."""
        return transition_stage(self, StageEvent.RESET)

    def evaluate_graduation(
        self, metrics: dict[str, Any], policy: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Report whether the current stage is ELIGIBLE to advance (CONCEPT:EX-AHE.harness.bounded-autonomous-allows-small).

        Read-only: it never changes the stage — promotion is a human action via
        :meth:`approve_stage`. ``metrics`` carries observed performance (e.g.
        ``paper_trades``, ``deflated_sharpe``, ``pbo``, ``hit_rate``,
        ``approved_advisories``, ``live_sharpe``, ``max_drawdown_pct``). Thresholds
        come from the policy's ``graduation`` block.
        """
        policy = policy or load_execution_policy()
        grad = policy.get("graduation", {}) or {}
        stage = self.limits.stage
        if stage == "paper":
            req = grad.get("paper_to_advisory", {})
            unmet = []
            if metrics.get("paper_trades", 0) < req.get("min_paper_trades", 0):
                unmet.append("min_paper_trades")
            if metrics.get("deflated_sharpe", 0.0) < req.get(
                "min_deflated_sharpe", 0.0
            ):
                unmet.append("min_deflated_sharpe")
            if metrics.get("pbo", 1.0) > req.get("max_pbo", 1.0):
                unmet.append("max_pbo")
            if metrics.get("hit_rate", 0.0) < req.get("min_hit_rate", 0.0):
                unmet.append("min_hit_rate")
            # Kyle surveillance gate (CONCEPT:EX-AHE.harness.sustained-adverse-selection): sustained adverse-selection /
            # legal-risk exposure blocks graduation. Default 1.0 ⇒ no-op until the
            # policy sets a tighter ``max_legal_risk``.
            if metrics.get("legal_risk_score", 0.0) > req.get("max_legal_risk", 1.0):
                unmet.append("max_legal_risk")
            return {
                "stage": stage,
                "next": "advisory",
                "eligible": not unmet,
                "unmet": unmet,
            }
        if stage == "advisory":
            req = grad.get("advisory_to_bounded", {})
            unmet = []
            if metrics.get("approved_advisories", 0) < req.get(
                "min_approved_advisories", 0
            ):
                unmet.append("min_approved_advisories")
            if metrics.get("live_sharpe", 0.0) < req.get("min_live_sharpe", 0.0):
                unmet.append("min_live_sharpe")
            if metrics.get("max_drawdown_pct", 1.0) > req.get("max_drawdown_pct", 1.0):
                unmet.append("max_drawdown_pct")
            return {
                "stage": stage,
                "next": "bounded_autonomous",
                "eligible": not unmet,
                "unmet": unmet,
            }
        return {
            "stage": stage,
            "next": None,
            "eligible": False,
            "unmet": ["already at terminal stage"],
        }

    def _live_needs_human(self, is_live: bool, human_approved: bool) -> bool:
        """Whether a live order is refused for lack of a human approval."""
        return (
            is_live and self.limits.require_human_approval_live and not human_approved
        )

    def pre_trade_check(
        self,
        symbol: str,
        qty: float,
        price: float,
        portfolio_equity: float,
        portfolio_cash: float,
        is_live: bool = False,
        human_approved: bool = False,
    ) -> RiskCheckResult:
        """Validate order before submission. Returns approval + adjusted qty.

        ``human_approved`` is a verified human approval of this order (the caller checked it);
        it lifts only the blanket live-approval refusal, never a limit.
        """
        if self.is_halted:
            return RiskCheckResult(
                False,
                "Trading is halted (kill switch active)",
                code="TRADING_HALTED",
            )

        if self._live_needs_human(is_live, human_approved):
            return RiskCheckResult(False, "Live trading requires human approval")

        # Staged execution gate (CONCEPT:EX-AHE.harness.bounded-autonomous-allows-small). Only bounded_autonomous may
        # submit live, and only within the policy's notional caps.
        if is_live:
            position_value = qty * price
            if self.limits.stage is not Stage.BOUNDED_AUTONOMOUS:
                return RiskCheckResult(
                    False,
                    f"{self.limits.stage} stage does not permit live orders "
                    "(paper-first; promote the stage to go live)",
                    code="STAGE_NOT_LIVE",
                )
            if (
                self.limits.require_human_above > 0
                and position_value > self.limits.require_human_above
            ):
                return RiskCheckResult(
                    False,
                    f"Order ${position_value:.2f} exceeds autonomous cap "
                    f"${self.limits.require_human_above:.2f}; human approval required",
                )
            if (
                self.limits.max_notional_per_trade > 0
                and position_value > self.limits.max_notional_per_trade
            ):
                return RiskCheckResult(
                    False,
                    f"Order ${position_value:.2f} exceeds per-trade notional cap "
                    f"${self.limits.max_notional_per_trade:.2f}",
                )

        # Position size check (Kelly cap)
        position_value = qty * price
        position_pct = (
            position_value / portfolio_equity if portfolio_equity > 0 else 1.0
        )
        if position_pct > self.limits.max_position_pct:
            max_qty = (self.limits.max_position_pct * portfolio_equity) / price
            return RiskCheckResult(
                approved=True,
                reason=f"Position sized down: {position_pct:.1%} > {self.limits.max_position_pct:.1%} limit",
                adjusted_qty=max_qty,
                risk_score=position_pct / self.limits.max_position_pct,
            )

        # Cash check
        if position_value > portfolio_cash:
            return RiskCheckResult(
                False,
                f"Insufficient cash: need ${position_value:.2f}, have ${portfolio_cash:.2f}",
            )

        return RiskCheckResult(
            True,
            "Approved",
            adjusted_qty=qty,
            risk_score=position_pct / self.limits.max_position_pct,
        )

    def check_drawdown(self, current_equity: float) -> RiskCheckResult:
        """Check portfolio drawdown against limits."""
        self._peak_equity = max(self._peak_equity, current_equity)

        if self._peak_equity <= 0:
            return RiskCheckResult(True, "No peak established yet")

        drawdown = (self._peak_equity - current_equity) / self._peak_equity
        self._breached["drawdown"] = drawdown >= self.limits.max_portfolio_drawdown_pct
        if self._breached["drawdown"]:
            self.halt(
                f"Max drawdown breached: {drawdown:.1%} >= {self.limits.max_portfolio_drawdown_pct:.1%}",
                source="drawdown",
            )
            return RiskCheckResult(
                False, f"CIRCUIT BREAKER: Drawdown {drawdown:.1%}", risk_score=1.0
            )

        return RiskCheckResult(
            True,
            f"Drawdown OK: {drawdown:.1%}",
            risk_score=drawdown / self.limits.max_portfolio_drawdown_pct,
        )

    def check_daily_loss(
        self, daily_pnl: float, portfolio_equity: float
    ) -> RiskCheckResult:
        """Check daily loss limit."""
        self._daily_pnl = daily_pnl
        if portfolio_equity <= 0:
            return RiskCheckResult(False, "No portfolio equity")

        daily_loss_pct = abs(min(0, daily_pnl)) / portfolio_equity
        self._breached["daily_loss"] = daily_loss_pct >= self.limits.max_daily_loss_pct
        if self._breached["daily_loss"]:
            self.halt(
                f"Daily loss limit breached: {daily_loss_pct:.1%}", source="daily_loss"
            )
            return RiskCheckResult(
                False,
                f"CIRCUIT BREAKER: Daily loss {daily_loss_pct:.1%}",
                risk_score=1.0,
            )

        return RiskCheckResult(
            True,
            f"Daily P&L: ${daily_pnl:.2f}",
            risk_score=daily_loss_pct / self.limits.max_daily_loss_pct,
        )

    def bayesian_kelly_size(
        self,
        wins: int,
        losses: int,
        cost: float,
        prior_alpha: float = 1.0,
        prior_beta: float = 1.0,
        fraction: float = 0.25,
    ) -> float:
        """Kelly under a Beta posterior, run by medulla (BayesianKellyAnalysis).

        The posterior is ``Beta(prior_alpha + wins, prior_beta + losses)``; the
        result is fractional-scaled and clamped to ``[0, max_position_pct]``.

        Raises:
            ComputeUnavailableError / MethodNotServedError: no served sizing.
        """
        alpha = prior_alpha + max(0, int(wins))
        beta = prior_beta + max(0, int(losses))
        f = float(
            run_analysis(
                "BayesianKellyAnalysis", alpha=alpha, beta=beta, c=cost, n_quadrature=50
            )
        )
        return max(0.0, min(f * fraction, self.limits.max_position_pct))

    def empirical_kelly_size(
        self,
        p: float,
        b: float,
        historical_returns: list[float],
        fraction: float = 0.25,
        n_simulations: int = 10000,
        seed: int = 42,
    ) -> float:
        """Resampled Kelly, run by medulla (EmpiricalKellyAnalysis).

        Fractional-scaled and clamped to ``[0, max_position_pct]``.

        Raises:
            ComputeUnavailableError / MethodNotServedError: no served sizing.
        """
        f = float(
            run_analysis(
                "EmpiricalKellyAnalysis",
                p=p,
                b=b,
                historical_returns=historical_returns,
                n_simulations=n_simulations,
                seed=seed,
            )
        )
        return max(0.0, min(f * fraction, self.limits.max_position_pct))


def _rank(stage: Stage) -> int:
    return STAGE_ORDER.index(stage)


def _stage_named(raw: object) -> Stage:
    try:
        return Stage(str(raw))
    except ValueError:
        raise GuardRefusal(
            "STAGE_UNKNOWN",
            "the stage is not one of the execution stages",
            stage=str(raw),
        ) from None


def _promotion_refusal(
    current: Stage, target: Stage, token: str | None, report: dict[str, Any] | None
) -> GuardRefusal | None:
    """The refusal of a promotion, or ``None`` when it may be taken."""
    if _rank(target) != _rank(current) + 1:
        return GuardRefusal(
            "STAGE_SKIP_REFUSED",
            "a promotion rises exactly one stage",
            stage=str(current),
            target=str(target),
        )
    if not _approval_valid(token):
        return GuardRefusal(
            "STAGE_APPROVAL_INVALID", "a valid human approval token is required"
        )
    unmet = (
        ["no graduation report"]
        if report is None or report.get("stage") != str(current)
        else list(report.get("unmet") or ())
        or ([] if report.get("eligible") else ["not eligible"])
    )
    if unmet:
        return GuardRefusal(
            "STAGE_GRADUATION_UNMET", "the graduation criteria are not met", unmet=unmet
        )
    return None


def _stage_target(
    guard: RiskGuard,
    event: StageEvent,
    target: str | None,
    token: str | None,
    report: dict[str, Any] | None,
) -> Stage:
    """The stage the event moves to, or the typed refusal."""
    current = Stage(guard.limits.stage)
    if event is StageEvent.RESET:
        return Stage.PAPER
    chosen = _stage_named(target)
    if event is StageEvent.DEMOTE:
        if _rank(chosen) >= _rank(current):
            raise GuardRefusal(
                "STAGE_SKIP_REFUSED",
                "a demotion goes to a lower stage",
                stage=str(current),
            )
        return chosen
    refusal = _promotion_refusal(current, chosen, token, report)
    if refusal is not None:
        raise refusal
    return chosen


def transition_stage(
    guard: RiskGuard,
    event: StageEvent,
    *,
    target: str | None = None,
    token: str | None = None,
    report: dict[str, Any] | None = None,
) -> Stage:
    """The one function that decides every stage edge and writes the stage (EMERALD-OPS-R029)."""
    chosen = _stage_target(guard, event, target, token, report)
    guard.limits.stage = chosen
    guard.limits.require_human_approval_live = chosen is not Stage.BOUNDED_AUTONOMOUS
    guard._persist()
    logger.warning("Execution stage is %s (%s)", chosen, event)
    return chosen


def _resume_refusal(guard: RiskGuard, approval: str | None) -> GuardRefusal | None:
    if not _approval_valid(approval):
        return GuardRefusal(
            "RESUME_APPROVAL_REQUIRED", "resuming trading needs the human approval"
        )
    source = guard._halt["source"]
    if source in ("drawdown", "daily_loss") and guard._breached.get(source, True):
        return GuardRefusal(
            "RESUME_BREAKER_STILL_BREACHED",
            "the breaker that halted trading has not read clear",
            source=source,
        )
    return None


def transition_halt(
    guard: RiskGuard,
    event: HaltEvent,
    *,
    reason: str = "",
    source: str = "manual",
    approval: str | None = None,
) -> HaltState:
    """The one function that decides every halt edge and persists the halt record (R030)."""
    state = HaltState(guard._halt["state"])
    if event is HaltEvent.HALT:
        if state is HaltState.HALTED:
            return state  # idempotent: the first halt keeps its source and reason
        guard._halt = {"state": HaltState.HALTED, "source": source, "reason": reason}
        logger.critical("TRADING HALTED (%s): %s", source, reason)
    else:
        if state is not HaltState.HALTED:
            raise GuardRefusal(
                "HALT_TRANSITION_ILLEGAL", "trading is not halted", state=str(state)
            )
        refusal = _resume_refusal(guard, approval)
        if refusal is not None:
            raise refusal
        guard._halt = {"state": HaltState.ACTIVE, "source": "", "reason": ""}
        logger.warning("Trading resumed")
    guard._persist()
    return HaltState(guard._halt["state"])
