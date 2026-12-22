"""Risk Guards — CONCEPT:EX-AHE.harness.ee-6 / OS-5.1

Pre-trade risk validation, circuit breakers, and kill switch.
All P0 controls for live trading safety.
"""

import json
import logging
import math
import os
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from emerald_exchange._cfg import Refusal
from emerald_exchange._engine import run_analysis
from emerald_exchange.live_gate import LIVE_CLOSED_REASON, require_stage_approval

logger = logging.getLogger(__name__)

# Valid execution stages, in promotion order. Paper-first is the hard default.
EXECUTION_STAGES = ("paper", "advisory", "bounded_autonomous")
_DEFAULT_POLICY_PATH = Path(__file__).parent / "data" / "execution_policy.json"
_DAY_S = 86400
STATE_UNREADABLE = "KILL_SWITCH_STATE_UNREADABLE"


def default_state_path() -> Path:
    """Where the served connector keeps the halt and the day's order value."""
    from scion_sdk import paths

    return paths.data_dir() / "emerald-exchange" / "risk_state.json"


class RiskState:
    """The halt and the order value of the last 24 hours, in one small file.

    Without a path the state lives in this process only. A file that exists and
    cannot be read or parsed gives ``None``, which every caller treats as halted.
    """

    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self.durable = path is not None
        self._memory: dict[str, Any] = {"halted": False, "orders": []}

    def read(self) -> dict[str, Any] | None:
        if self._path is None:
            return self._memory
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            if not isinstance(data["halted"], bool):
                return None
            orders = [[float(at), float(value)] for at, value in data["orders"]]
        except FileNotFoundError:
            return {"halted": False, "orders": []}
        except (OSError, ValueError, TypeError, KeyError):
            return None
        return {"halted": data["halted"], "orders": orders}

    def write(self, data: dict[str, Any]) -> None:
        """Replace the state atomically. Raises ``OSError`` when it cannot."""
        if self._path is None:
            self._memory = data
            return
        self._path.parent.mkdir(parents=True, exist_ok=True)
        draft = self._path.with_suffix(f".{os.getpid()}.tmp")
        draft.write_text(json.dumps(data), encoding="utf-8")
        os.replace(draft, self._path)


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
    stage: str = "paper"
    max_notional_per_trade: float = 0.0  # 0 ⇒ unset (no per-trade cap beyond pct)
    max_daily_notional: float = 0.0
    require_human_above: float = 0.0  # bounded-auto orders above this need approval
    prediction_market_cost_thresholds: dict[str, float] = field(
        default_factory=lambda: {"polymarket": 0.08, "kalshi": 0.08}
    )

    @classmethod
    def from_execution_policy(cls, policy: dict[str, Any]) -> "RiskLimits":
        """Build limits from an execution-policy dict (see execution_policy.json).

        ``paper``/``advisory`` keep ``require_human_approval_live=True`` so live
        orders are blocked; ``bounded_autonomous`` sets it False and relies on the
        notional caps. Stage promotion is a human action — never inferred here.
        """
        stage = str(policy.get("stage", "paper"))
        if stage not in EXECUTION_STAGES:
            logger.warning("unknown execution stage %r; forcing 'paper'", stage)
            stage = "paper"
        caps = policy.get("bounded_autonomous", {}) or {}
        return cls(
            stage=stage,
            require_human_approval_live=(stage != "bounded_autonomous"),
            max_notional_per_trade=float(caps.get("max_notional_per_trade", 0.0)),
            max_daily_notional=float(caps.get("max_daily_notional", 0.0)),
            require_human_above=float(caps.get("require_human_above", 0.0)),
        )


def limits_from_settings(settings: dict[str, Any]) -> RiskLimits:
    """The limits the server starts with, from ``trading.risk_limits``.

    Raises:
        Refusal: ``EXECUTION_STAGE_UNKNOWN`` for a stage that does not exist, and
            ``OWNER_APPROVAL_MISSING`` for a setting that would let an order go
            without a person while no owner approval is on record.
    """
    values = dict(settings)
    approval_row = str(values.pop("stage_approval", ""))
    limits = RiskLimits(**values)
    if limits.stage not in EXECUTION_STAGES:
        raise Refusal("EXECUTION_STAGE_UNKNOWN", f"use one of {EXECUTION_STAGES}")
    without_person = limits.require_human_approval_live is not True
    require_stage_approval(
        "bounded_autonomous" if without_person else limits.stage, approval_row
    )
    return limits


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


class RiskGuard:
    """Pre-trade and runtime risk validation engine. CONCEPT:EX-AHE.harness.ee-6."""

    def __init__(
        self, limits: RiskLimits | None = None, state_path: Path | None = None
    ):
        self.limits = limits or RiskLimits()
        self._daily_pnl: float = 0.0
        self._peak_equity: float = 0.0
        self._state = RiskState(state_path)
        self._lock = threading.Lock()
        # A halt that could not be written still holds in this process.
        self._unsaved_halt: bool = False

    @property
    def is_halted(self) -> bool:
        state = self._state.read()
        return self._unsaved_halt or state is None or state["halted"]

    def halt(self, reason: str = "Manual kill switch") -> bool:
        """Emergency kill switch — CONCEPT:AU-OS.config.secrets-authentication.

        It changes only this connector's own state. Returns whether the halt is
        saved, so that it survives a restart.
        """
        with self._lock:
            state = self._state.read()
            saved = state is not None and state["halted"] and not self._unsaved_halt
            if not saved:
                try:
                    self._state.write({**(state or {"orders": []}), "halted": True})
                    self._unsaved_halt = False
                except OSError as exc:
                    self._unsaved_halt = True
                    logger.critical("Halt not saved: error_type=%s", type(exc).__name__)
        logger.critical("🛑 TRADING HALTED: %s", reason)
        return self._state.durable and not self._unsaved_halt

    def stop(self, reason: str, open_orders: int | None = None) -> dict[str, Any]:
        """Halt and report what the halt did and did not do."""
        durable = self.halt(reason)
        report: dict[str, Any] = {
            "status": "HALTED",
            "halted": True,
            "durable": durable,
            "open_orders": open_orders,
            "note": "New orders and payments are refused. No open order is "
            "cancelled and no venue is called; open_orders is null when this "
            "connector does not know the number.",
        }
        if not durable:
            report["warning"] = (
                "NOT DURABLE: the halt holds only while this process runs; "
                "a restart lifts it"
            )
        return report

    def resume(self) -> None:
        """Lift the halt, or refuse when the state cannot be read and rewritten."""
        with self._lock:
            state = self._state.read()
            if state is None:
                raise Refusal(STATE_UNREADABLE)
            try:
                self._state.write({**state, "halted": False})
            except OSError:
                raise Refusal(STATE_UNREADABLE) from None
            self._unsaved_halt = False
        logger.warning("⚠️ Trading resumed — ensure conditions are safe")

    def _reserve_notional(self, value: float) -> str:
        """Count ``value`` against the 24-hour cap; a reason when it does not fit.

        The value is counted when the check passes, so a venue failure after it
        still uses up the cap.
        """
        cap = self.limits.max_daily_notional
        if cap <= 0:
            return ""
        with self._lock:
            state = self._state.read()
            if state is None:
                return f"{STATE_UNREADABLE}: the order value of today is unknown"
            now = time.time()
            orders = [o for o in state["orders"] if o[0] > now - _DAY_S]
            spent = sum(o[1] for o in orders)
            if spent + value > cap:
                return (
                    f"Order ${value:.2f} exceeds the daily notional cap "
                    f"${cap:.2f}; ${spent:.2f} used in the last 24 hours"
                )
            try:
                self._state.write({**state, "orders": [*orders, [now, value]]})
            except OSError:
                return f"{STATE_UNREADABLE}: the order value cannot be saved"
        return ""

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

    def approve_stage(self, new_stage: str, token: str, approval_row: str = "") -> bool:
        """Promote the execution stage — a HUMAN action gated by a secret token.

        Requires ``token`` to match ``EMERALD_STAGE_APPROVAL_TOKEN`` from the
        environment. The agent itself can never call this successfully (it has no
        token), enforcing the "never self-escalate" rule. ``bounded_autonomous`` also
        needs the owner's approval on record. Returns True on success.
        """
        if new_stage not in EXECUTION_STAGES:
            logger.error("approve_stage: unknown stage %r", new_stage)
            return False
        expected = os.getenv("EMERALD_STAGE_APPROVAL_TOKEN", "")
        if not expected or token != expected:
            logger.error("approve_stage: invalid or missing approval token")
            return False
        try:
            require_stage_approval(new_stage, approval_row)
        except Refusal as refused:
            logger.error("approve_stage: %s", refused.code)
            return False
        self.limits.stage = new_stage
        self.limits.require_human_approval_live = new_stage != "bounded_autonomous"
        logger.warning("✅ Execution stage promoted to %s (human-approved)", new_stage)
        return True

    def pre_trade_check(
        self,
        symbol: str,
        qty: float,
        price: float,
        portfolio_equity: float,
        portfolio_cash: float,
        is_live: bool = False,
    ) -> RiskCheckResult:
        """Validate order before submission. Returns approval + adjusted qty."""
        if self.is_halted:
            return RiskCheckResult(False, "Trading is halted (kill switch active)")

        if is_live:
            return RiskCheckResult(False, LIVE_CLOSED_REASON)

        if not (math.isfinite(price) and price > 0):
            return RiskCheckResult(False, "PRICE_UNAVAILABLE: no valid price")
        if not (math.isfinite(qty) and qty > 0):
            return RiskCheckResult(False, "QUANTITY_INVALID: qty must be above 0")

        # Position size check (Kelly cap)
        position_pct = (
            qty * price / portfolio_equity if portfolio_equity > 0 else math.inf
        )
        final_qty, reason = qty, "Approved"
        if position_pct > self.limits.max_position_pct:
            final_qty = self.limits.max_position_pct * max(portfolio_equity, 0) / price
            reason = f"Position sized down: {position_pct:.1%} > {self.limits.max_position_pct:.1%} limit"
        if not final_qty > 0:
            return RiskCheckResult(False, "No portfolio equity to size the order")

        value = final_qty * price
        if value > portfolio_cash:
            return RiskCheckResult(
                False,
                f"Insufficient cash: need ${value:.2f}, have ${portfolio_cash:.2f}",
            )

        refused = self._reserve_notional(value)
        if refused:
            return RiskCheckResult(False, refused)

        return RiskCheckResult(
            True,
            reason,
            adjusted_qty=final_qty,
            risk_score=position_pct / self.limits.max_position_pct,
        )

    def check_drawdown(self, current_equity: float) -> RiskCheckResult:
        """Check portfolio drawdown against limits."""
        self._peak_equity = max(self._peak_equity, current_equity)

        if self._peak_equity <= 0:
            return RiskCheckResult(True, "No peak established yet")

        drawdown = (self._peak_equity - current_equity) / self._peak_equity
        if drawdown >= self.limits.max_portfolio_drawdown_pct:
            self.halt(
                f"Max drawdown breached: {drawdown:.1%} >= {self.limits.max_portfolio_drawdown_pct:.1%}"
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
        if daily_loss_pct >= self.limits.max_daily_loss_pct:
            self.halt(f"Daily loss limit breached: {daily_loss_pct:.1%}")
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
