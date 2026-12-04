"""Risk Management MCP Tools — CONCEPT:AU-AHE.assimilation.skill-workflow-ingest / OS-5.1."""

import json
from typing import Any

from emerald_exchange.backends import ExchangeBackend
from emerald_exchange.risk_guards import RiskGuard


def register_risk_tools(
    mcp: Any, backend: ExchangeBackend, risk_guard: RiskGuard
) -> None:

    @mcp.tool(tags=["risk"])
    def emerald_risk(
        action: str,
        daily_pnl: float = 0.0,
        win_rate: float = 0.5,
        win_loss_ratio: float = 1.5,
        wins: int = 0,
        losses: int = 0,
        cost: float = 0.5,
        fraction: float = 0.25,
        p: float = 0.5,
        b: float = 1.0,
        historical_returns_json: str = "[]",
        n_simulations: int = 10000,
        seed: int = 42,
    ) -> str:
        """Risk management and monitoring. CONCEPT:AU-AHE.assimilation.skill-workflow-ingest

        Actions:
        - 'status': Current risk status (halted?, drawdown, daily PnL)
        - 'drawdown_check': Check portfolio drawdown against limits
        - 'daily_loss_check': Check daily loss against limits
        - 'kelly': Fractional-Kelly stake served by medulla, with the cap sent
        - 'bayesian_kelly': Beta-posterior Kelly sizing (engine-backed, uncertainty-aware)
        - 'empirical_kelly': Monte-Carlo Kelly sizing over a realized return
          distribution (engine-backed). params: p, b, historical_returns_json
          (JSON list), fraction, n_simulations, seed. Capped at max_position_pct.
        - 'limits': Show current risk limits configuration

        Kelly sizes are run by medulla; an unreachable engine or an
        unserved analysis returns its error payload.
        """
        from scion_sdk.compute import (
            ComputeUnavailableError,
            MethodNotServedError,
        )

        from emerald_exchange._engine import engine_error

        try:
            return _dispatch(
                action,
                daily_pnl,
                win_rate,
                win_loss_ratio,
                wins,
                losses,
                cost,
                fraction,
                p,
                b,
                historical_returns_json,
                n_simulations,
                seed,
            )
        except (ComputeUnavailableError, MethodNotServedError) as exc:
            return json.dumps(engine_error(exc))

    def _dispatch(
        action: str,
        daily_pnl: float,
        win_rate: float,
        win_loss_ratio: float,
        wins: int,
        losses: int,
        cost: float,
        fraction: float,
        p: float,
        b: float,
        historical_returns_json: str,
        n_simulations: int,
        seed: int,
    ) -> str:
        if action == "status":
            acct = backend.get_account()
            return json.dumps(
                {
                    "halted": risk_guard.is_halted,
                    "equity": acct.equity,
                    "peak_equity": risk_guard._peak_equity,
                    "exchange": backend.name,
                    "mode": backend.mode,
                }
            )
        elif action == "drawdown_check":
            acct = backend.get_account()
            check = risk_guard.check_drawdown(acct.equity)
            return json.dumps(
                {
                    "approved": check.approved,
                    "reason": check.reason,
                    "risk_score": check.risk_score,
                    "halted": risk_guard.is_halted,
                }
            )
        elif action == "daily_loss_check":
            acct = backend.get_account()
            check = risk_guard.check_daily_loss(daily_pnl, acct.equity)
            return json.dumps(
                {
                    "approved": check.approved,
                    "reason": check.reason,
                    "risk_score": check.risk_score,
                    "halted": risk_guard.is_halted,
                }
            )
        elif action == "kelly":
            from emerald_exchange import analyses

            sized = analyses.position_size(
                accuracy=win_rate,
                win_loss_ratio=win_loss_ratio,
                fraction=fraction,
                max_risk=risk_guard.limits.max_position_pct,
            )
            if "error" in sized:
                return json.dumps(sized)
            return json.dumps(
                {**sized, "max_position_pct": risk_guard.limits.max_position_pct}
            )
        elif action == "bayesian_kelly":
            size = risk_guard.bayesian_kelly_size(
                wins=wins, losses=losses, cost=cost, fraction=fraction
            )
            return json.dumps(
                {
                    "bayesian_kelly_fraction": size,
                    "wins": wins,
                    "losses": losses,
                    "cost": cost,
                    "fraction": fraction,
                    "max_position_pct": risk_guard.limits.max_position_pct,
                }
            )
        elif action == "empirical_kelly":
            try:
                historical_returns = json.loads(historical_returns_json or "[]")
            except json.JSONDecodeError as exc:
                return json.dumps(
                    {"error": f"invalid historical_returns_json: {type(exc).__name__}"}
                )
            size = risk_guard.empirical_kelly_size(
                p=p,
                b=b,
                historical_returns=historical_returns,
                fraction=fraction,
                n_simulations=n_simulations,
                seed=seed,
            )
            return json.dumps(
                {
                    "empirical_kelly_fraction": size,
                    "p": p,
                    "b": b,
                    "n_history": len(historical_returns),
                    "fraction": fraction,
                    "max_position_pct": risk_guard.limits.max_position_pct,
                }
            )
        elif action == "limits":
            lim = risk_guard.limits
            return json.dumps(
                {
                    "max_position_pct": lim.max_position_pct,
                    "max_portfolio_drawdown_pct": lim.max_portfolio_drawdown_pct,
                    "max_daily_loss_pct": lim.max_daily_loss_pct,
                    "regime_shift_halt": lim.regime_shift_halt,
                    "require_human_approval_live": lim.require_human_approval_live,
                }
            )
        return json.dumps({"error": f"Unknown action: {action}"})
