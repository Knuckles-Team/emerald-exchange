"""The one assembly of the Emerald Exchange server (SDK-CONNECTOR-CONTROL-R071).

The packaged connector (``emerald_exchange.connector``) and the console script
(``emerald-exchange-mcp``) both build the server through the SDK's ``build_server``;
this module is the one place that adds the trading domains to it, over the one
configured backend. There is no second assembly.
"""

from __future__ import annotations

import json
import logging
import sys
from functools import lru_cache
from typing import Any

from scion_sdk.connector_hooks import RegistrationContext

logger = logging.getLogger(__name__)


class Runtime:
    """The configured exchange backend, its risk guard and the payment and XRPL services."""

    def __init__(self) -> None:
        from scion_sdk import paths
        from scion_sdk.config import setting

        from emerald_exchange.backends import PaperBackend, TradingMode, create_backend
        from emerald_exchange.mcp.mcp_payments import default_service
        from emerald_exchange.risk_guards import GuardStateStore, RiskGuard, RiskLimits
        from emerald_exchange.xrpl.session import default_session

        config_path = paths.config_dir() / "config.json"
        trading_config: dict[str, Any] = {}
        if config_path.exists():
            try:
                with open(config_path) as f:
                    trading_config = json.load(f).get("trading", {})
            except (OSError, json.JSONDecodeError) as e:
                logger.warning("Operation failed: error_type=%s", type(e).__name__)
        self.exchange = trading_config.get("default_exchange", "paper")
        self.mode = TradingMode(trading_config.get("default_mode", "paper"))
        exchange_config = trading_config.get("exchanges", {}).get(self.exchange, {})
        resolved: dict[str, Any] = {}
        for key, val in exchange_config.items():
            if isinstance(val, str) and key.endswith("_env"):
                resolved[key.replace("_env", "")] = setting(val, "")
            elif key not in ("enabled",):
                resolved[key] = val
        self.backend = create_backend(self.exchange, resolved, self.mode)
        self.backend.connect()
        self.paper_backend = (
            self.backend if self.backend.mode == "paper" else PaperBackend()
        )
        risk_config = trading_config.get("risk_limits", {})
        self.risk_guard = RiskGuard(
            RiskLimits(**risk_config) if risk_config else None,
            store=GuardStateStore(paths.data_dir() / "guard-state.json"),
        )
        self.xrpl_session = default_session(self.risk_guard)
        self.payment_service = default_service(self.risk_guard, self.xrpl_session)


@lru_cache(maxsize=1)
def runtime() -> Runtime:
    """The process's one runtime, built on first use."""
    return Runtime()


def read_operations() -> Any:
    """The exchange read operations over the configured backend (the SDK's per-call client)."""
    from emerald_exchange.exchange_operations import ExchangeReadOperations

    return ExchangeReadOperations(runtime().backend)


def register_domains(context: RegistrationContext) -> None:
    """Add every trading domain, resource and analytic action to the connector's server."""
    mcp = context.server
    live = runtime()
    backend, risk_guard = live.backend, live.risk_guard
    xrpl_session, payment_service = live.xrpl_session, live.payment_service
    print(f"Emerald Exchange MCP: {live.exchange} ({live.mode})", file=sys.stderr)

    from emerald_exchange.mcp.mcp_banking import register_banking_tools
    from emerald_exchange.mcp.mcp_chain_trades import register_chain_trade_tools
    from emerald_exchange.mcp.mcp_crypto import register_crypto_tools
    from emerald_exchange.mcp.mcp_debate import register_debate_tools
    from emerald_exchange.mcp.mcp_derivatives import register_derivatives_tools
    from emerald_exchange.mcp.mcp_fundamentals import register_fundamentals_tools
    from emerald_exchange.mcp.mcp_journal import register_journal_tools
    from emerald_exchange.mcp.mcp_kg_ingest import register_kg_ingest_tools
    from emerald_exchange.mcp.mcp_market_making import register_market_making_tools
    from emerald_exchange.mcp.mcp_orders import register_order_tools
    from emerald_exchange.mcp.mcp_payments import register_payments_tools
    from emerald_exchange.mcp.mcp_prediction_markets import (
        register_prediction_market_tools,
    )
    from emerald_exchange.mcp.mcp_risk import register_risk_tools
    from emerald_exchange.mcp.mcp_signals import register_signal_tools
    from emerald_exchange.mcp.mcp_statarb import register_statarb_tools
    from emerald_exchange.mcp.mcp_strategy import register_strategy_tools
    from emerald_exchange.mcp.mcp_wallet_intel import register_wallet_intel_tools
    from emerald_exchange.mcp.mcp_wallet_operation import (
        register_wallet_operation_tools,
    )
    from emerald_exchange.mcp.mcp_x402 import (
        register_x402_resources,
        register_x402_tools,
    )
    from emerald_exchange.mcp.mcp_xrpl import register_xrpl_tools

    registrars = [
        ("crypto", "CRYPTOTOOL", lambda m: register_crypto_tools(m, backend)),
        ("debate", "DEBATETOOL", register_debate_tools),
        ("derivatives", "DERIVATIVESTOOL", register_derivatives_tools),
        ("market_making", "MARKET_MAKINGTOOL", register_market_making_tools),
        (
            "order",
            "ORDERTOOL",
            lambda m: register_order_tools(m, backend, risk_guard, live.paper_backend),
        ),
        ("risk", "RISKTOOL", lambda m: register_risk_tools(m, backend, risk_guard)),
        ("signal", "SIGNALTOOL", lambda m: register_signal_tools(m, backend)),
        ("statarb", "STATARBTOOL", register_statarb_tools),
        ("strategy", "STRATEGYTOOL", register_strategy_tools),
        (
            "prediction_market",
            "PREDICTION_MARKETTOOL",
            lambda m: register_prediction_market_tools(m, risk_guard),
        ),
        ("fundamentals", "FUNDAMENTALSTOOL", register_fundamentals_tools),
        ("wallet_intel", "WALLET_INTELTOOL", register_wallet_intel_tools),
        (
            "wallet_operation",
            "WALLET_OPERATIONTOOL",
            lambda m: register_wallet_operation_tools(m, backend, risk_guard),
        ),
        (
            "xrpl",
            "XRPLTOOL",
            lambda m: register_xrpl_tools(m, risk_guard, xrpl_session),
        ),
        (
            "payments",
            "PAYMENTSTOOL",
            lambda m: register_payments_tools(m, risk_guard, payment_service),
        ),
        (
            "x402",
            "X402TOOL",
            lambda m: register_x402_tools(m, risk_guard, xrpl_session),
        ),
        ("banking", "BANKINGTOOL", register_banking_tools),
        ("chain", "CHAINTOOL", register_chain_trade_tools),
        ("journal", "JOURNALTOOL", register_journal_tools),
        (
            "kg_ingest",
            "KG_INGESTTOOL",
            lambda m: register_kg_ingest_tools(m, backend),
        ),
    ]

    from emerald_exchange.analytic_tools import serve_analytic_actions

    serve_analytic_actions(
        mcp, registrars, rename={"ee_prediction_markets": "emerald_prediction_markets"}
    )

    from emerald_exchange.xrpl.resources import register_resources

    register_resources(mcp)
    register_x402_resources(mcp)
