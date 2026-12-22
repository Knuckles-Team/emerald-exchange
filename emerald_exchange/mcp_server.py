"""Emerald Exchange MCP Server

Unified Finance MCP exposing all trading tools via action-routed domains.
"""

import json
import logging
import sys
from pathlib import Path

from scion_sdk.connector_hooks import RegistrationContext

logger = logging.getLogger(__name__)


def get_mcp_instance():
    """The declared connector's server and its parsed arguments."""
    from scion_sdk.connector import build_server

    args, mcp = build_server("emerald_exchange")
    return mcp, args


def register_trading_surface(context: RegistrationContext) -> None:
    """Register every served tool over the configured backend and one risk guard."""
    from scion_sdk.config import setting
    from scion_sdk.mcp.tool_surface import register_tool_surface

    mcp = context.server

    # Load config
    from scion_sdk import paths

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
    from emerald_exchange.mcp.mcp_payments import (
        default_service,
        register_payments_tools,
    )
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
    from emerald_exchange.xrpl.session import default_session

    config_path = paths.config_dir() / "config.json"
    trading_config: dict = {}
    if config_path.exists():
        try:
            with open(config_path) as f:
                full_config = json.load(f)
            trading_config = full_config.get("trading", {})
        except (OSError, json.JSONDecodeError) as e:
            logger.warning("Operation failed: error_type=%s", type(e).__name__)

    # Initialize exchange backend
    from emerald_exchange.backends import TradingMode, create_backend
    from emerald_exchange.risk_guards import (
        RiskGuard,
        default_state_path,
        limits_from_settings,
    )

    default_exchange = trading_config.get("default_exchange", "paper")
    default_mode = TradingMode(trading_config.get("default_mode", "paper"))
    exchange_config = trading_config.get("exchanges", {}).get(default_exchange, {})

    # Resolve env vars for API keys
    resolved_config: dict = {}
    for key, val in exchange_config.items():
        if isinstance(val, str) and key.endswith("_env"):
            resolved_config[key.replace("_env", "")] = setting(val, "")
        elif key not in ("enabled",):
            resolved_config[key] = val

    backend = create_backend(default_exchange, resolved_config, default_mode)
    backend.connect()

    # Initialize risk guard
    risk_guard = RiskGuard(
        limits_from_settings(trading_config.get("risk_limits", {})),
        default_state_path(),
    )
    xrpl_session = default_session(risk_guard)
    payment_service = default_service(risk_guard, xrpl_session)

    print(
        f"🟢 Emerald Exchange MCP: {default_exchange} ({default_mode})", file=sys.stderr
    )

    # Register every trading domain through the one central tool surface
    # (CONCEPT:AU-ECO.mcp.tool-mode-standardization). Each `<TAG>TOOL` env var defaults True, so the default
    # condensed mode registers all 14 domains exactly as the prior unconditional
    # calls did; operators can disable a domain, and verbose/both mode adds the
    # 1:1 surface over the backend's methods.
    registrars = [
        ("crypto", "CRYPTOTOOL", lambda m: register_crypto_tools(m, backend)),
        ("debate", "DEBATETOOL", register_debate_tools),
        ("derivatives", "DERIVATIVESTOOL", register_derivatives_tools),
        ("market_making", "MARKET_MAKINGTOOL", register_market_making_tools),
        ("order", "ORDERTOOL", lambda m: register_order_tools(m, backend, risk_guard)),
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
    # Exchange API operations: one typed tool per backend method. Quotes,
    # history, positions and account reads are these operation tools, so the
    # old market_data/portfolio action tools are not served again.
    from emerald_exchange.exchange_operations import ExchangeReadOperations

    read_operations = ExchangeReadOperations(backend)
    registered_tags = register_tool_surface(
        mcp,
        service="emerald-exchange",
        package_root=Path(__file__).parent,
        registrars=[],
        verbose_targets=[
            {
                # Reads only: order writes stay behind the risk guard.
                "client_cls": ExchangeReadOperations,
                "get_client": lambda: read_operations,
                "tool_prefix": "emerald",
            }
        ],
    )
    logger.debug("Registered tool domains: %s", registered_tags)

    # Computed/analytic tools (not exchange operations): one typed tool per action.
    from emerald_exchange.analytic_tools import serve_analytic_actions

    serve_analytic_actions(
        mcp, registrars, rename={"ee_prediction_markets": "emerald_prediction_markets"}
    )

    from emerald_exchange.xrpl.resources import register_resources

    register_resources(mcp)
    register_x402_resources(mcp)


def mcp_server() -> None:
    """Console-script entry point: serve the declared connector."""
    from scion_sdk.connector import run

    run("emerald_exchange")


if __name__ == "__main__":
    mcp_server()
