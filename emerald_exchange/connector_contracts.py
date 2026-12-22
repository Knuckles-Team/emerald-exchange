"""Surface contracts: tool use, links, data locations and business roles."""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

_REFUSALS = (
    Refusal("ACCESS_DENIED", "the credential lacks access to the operation"),
    Refusal("INVALID_ARGUMENT", "the upstream system rejects the input"),
)

CONTRACTS = (
    ToolUseContract(
        "emerald-list-backends",
        (
            ToolStep(
                "emerald_exchange_exchanges",
                params=(),
                result=(
                    "available",
                    "active",
                    "mode",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
        ),
        description="List the exchange backends, the active one and its trading mode.",
    ),
    ToolUseContract(
        "emerald-read-account",
        (
            ToolStep(
                "emerald_exchange_exchanges",
                params=(),
                result=(
                    "available",
                    "active",
                    "mode",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_account",
                params=(),
                result=(
                    "equity",
                    "cash",
                    "buying_power",
                    "margin_used",
                    "currency",
                    "exchange",
                    "account_id",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_positions",
                params=(),
                result=(
                    "symbol",
                    "qty",
                    "avg_entry_price",
                    "current_price",
                    "unrealized_pnl",
                    "side",
                    "exchange",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
        ),
        description="Confirm the active backend, then read the account balances and open positions.",
    ),
    ToolUseContract(
        "emerald-quote-symbol",
        (
            ToolStep(
                "emerald_exchange_get_quote",
                params=("symbol",),
                result=(
                    "symbol",
                    "bid",
                    "ask",
                    "last",
                    "volume",
                    "timestamp",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
        ),
        description="Read the latest quote of one symbol on the active backend.",
    ),
    ToolUseContract(
        "emerald-read-bars",
        (
            ToolStep(
                "emerald_exchange_get_historical",
                params=(
                    "symbol",
                    "period",
                    "interval",
                ),
                result=(
                    "timestamp",
                    "open",
                    "high",
                    "low",
                    "close",
                    "volume",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
        ),
        description="Read OHLCV bars of one symbol for a period and interval.",
    ),
    ToolUseContract(
        "emerald-read-stock-bars",
        (
            ToolStep(
                "emerald_exchange_get_stock_quote",
                params=(
                    "symbol",
                    "feed",
                    "license_tag",
                    "mode",
                    "since",
                ),
                result=(
                    "quotes",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_stock_bars",
                params=(
                    "symbol",
                    "start",
                    "end",
                    "timeframe",
                    "adjustment",
                    "feed",
                    "license_tag",
                    "mode",
                    "limit",
                    "page_token",
                    "since",
                    "session_scope",
                ),
                result=(
                    "bars",
                    "next_page_token",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
        ),
        description="Read an Alpaca quote and a bounded page of bars with explicit feed and adjustment labels.",
    ),
    ToolUseContract(
        "emerald-read-stock-events",
        (
            ToolStep(
                "emerald_exchange_get_stock_news",
                params=(
                    "symbol",
                    "start",
                    "end",
                    "license_tag",
                    "mode",
                    "limit",
                    "page_token",
                    "since",
                ),
                result=(
                    "news",
                    "next_page_token",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_stock_dividends",
                params=(
                    "symbol",
                    "start",
                    "end",
                    "license_tag",
                    "mode",
                    "limit",
                    "page_token",
                    "since",
                ),
                result=(
                    "dividends",
                    "next_page_token",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_company_records",
                params=(
                    "symbol",
                    "dataset",
                    "license_tag",
                    "mode",
                    "since",
                ),
                result=(
                    "records",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
        ),
        description="Read news, dividends and company profile, income, earnings or logo records of one symbol.",
    ),
    ToolUseContract(
        "emerald-read-exchange-candles",
        (
            ToolStep(
                "emerald_exchange_exchanges",
                params=(),
                result=(
                    "available",
                    "active",
                    "mode",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_exchange_history",
                params=(
                    "symbol",
                    "start",
                    "end",
                    "interval",
                    "license_tag",
                    "mode",
                    "limit",
                    "page_token",
                    "since",
                ),
                result=(
                    "candles",
                    "next_page_token",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
        ),
        description="Confirm a CCXT backend is active, then read one bounded page of exchange candles.",
    ),
    ToolUseContract(
        "emerald-read-multi-asset",
        (
            ToolStep(
                "emerald_exchange_get_multi_asset_records",
                params=(
                    "kind",
                    "tenant_id",
                    "source_id",
                    "license_tag",
                    "mode",
                    "base",
                    "quote",
                    "dataset",
                    "symbol",
                    "start",
                    "end",
                    "attom_id",
                    "max_age_days",
                    "since",
                ),
                result=(
                    "records",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
        ),
        description="Read foreign exchange, commodity, spot gold or property valuation observations.",
    ),
    ToolUseContract(
        "emerald-snapshot-account",
        (
            ToolStep(
                "emerald_exchange_get_account_snapshot",
                params=(),
                result=(
                    "account_id",
                    "equity",
                    "cash",
                    "buying_power",
                    "positions",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_account_positions",
                params=(),
                result=(
                    "account_id",
                    "position_id",
                    "symbol",
                    "qty",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
        ),
        description="Read the Alpaca account with its positions, then the positions with stable identities.",
    ),
    ToolUseContract(
        "emerald-import-statement",
        (
            ToolStep(
                "emerald_exchange_get_account",
                params=(),
                result=(
                    "account_id",
                    "equity",
                    "cash",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_csv_activities",
                params=(
                    "content",
                    "mapping",
                    "tenant_id",
                    "instrument_id",
                    "license_tag",
                    "mode",
                    "since",
                ),
                result=(
                    "records",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
        ),
        description="Check the account identity, then turn a statement CSV into validated activity records.",
    ),
    ToolUseContract(
        "emerald-check-order",
        (
            ToolStep(
                "emerald_exchange_get_order_status",
                params=("order_id",),
                result=(
                    "order_id",
                    "status",
                    "filled_qty",
                    "average_price",
                    "fees",
                    "exchange",
                    "timestamp",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal("NOT_FOUND", "the exchange has no order with the id"),
                ),
            ),
            ToolStep(
                "emerald_exchange_get_positions",
                params=(),
                result=(
                    "symbol",
                    "qty",
                    "avg_entry_price",
                    "current_price",
                    "unrealized_pnl",
                    "side",
                    "exchange",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                ),
            ),
        ),
        description="Read the status of a submitted order and the positions it changed.",
    ),
    ToolUseContract(
        "emerald-read-prediction-markets",
        (
            ToolStep(
                "emerald_exchange_list_markets",
                params=("venue", "status", "limit", "cursor", "event_id"),
                result=("markets", "next_cursor"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_exchange_search_markets",
                params=("venue", "query", "status", "limit"),
                result=("markets",),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_exchange_get_market",
                params=("venue", "market_id"),
                result=("market",),
                refusals=_REFUSALS,
            ),
        ),
        description="Find a prediction market on one venue and read it by id.",
    ),
    ToolUseContract(
        "emerald-read-prediction-events",
        (
            ToolStep(
                "emerald_exchange_list_events",
                params=("venue", "status", "limit", "cursor"),
                result=("events", "next_cursor"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_exchange_search_events",
                params=("venue", "query", "status", "limit"),
                result=("events",),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_exchange_get_event",
                params=("venue", "event_id"),
                result=("event",),
                refusals=_REFUSALS,
            ),
        ),
        description="Find a prediction-market event on one venue and read it by id.",
    ),
    ToolUseContract(
        "emerald-read-orders",
        (
            ToolStep(
                "emerald_exchange_list_orders",
                params=("status", "limit"),
                result=(
                    "records",
                    "source",
                    "as_of",
                    "session",
                    "currency",
                    "unit",
                    "provenance",
                ),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_exchange_search_orders",
                params=("query", "status", "limit"),
                result=(
                    "records",
                    "source",
                    "as_of",
                    "session",
                    "currency",
                    "unit",
                    "provenance",
                ),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_exchange_get_order",
                params=("order_id",),
                result=(
                    "records",
                    "source",
                    "as_of",
                    "session",
                    "currency",
                    "unit",
                    "provenance",
                ),
                refusals=_REFUSALS,
            ),
        ),
        description="List, search and read the orders the active backend holds.",
    ),
    ToolUseContract(
        "emerald-xrpl-send-payment",
        (
            ToolStep(
                "emerald_xrpl_wallet_load",
                params=("wallet_ref",),
                result=("wallet_ref", "address"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_trust_get",
                params=("address", "issuer"),
                result=("account", "lines"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_spend_status",
                params=("address",),
                result=("halted", "breaker_open", "network", "limits"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_send_xrp",
                params=(
                    "destination",
                    "amount",
                    "wallet_ref",
                    "request_id",
                    "execute",
                    "confirmation",
                ),
                result=(
                    "executed",
                    "network",
                    "fee_drops",
                    "destination",
                    "plan_digest",
                    "ledger_result",
                    "hash",
                ),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_send_rlusd",
                params=(
                    "destination",
                    "amount",
                    "wallet_ref",
                    "request_id",
                    "execute",
                    "confirmation",
                ),
                result=(
                    "executed",
                    "network",
                    "fee_drops",
                    "destination",
                    "plan_digest",
                    "ledger_result",
                    "hash",
                ),
                refusals=_REFUSALS,
            ),
        ),
        description="Send XRP or RLUSD after a preview and an owner confirmation of the exact plan.",
    ),
    ToolUseContract(
        "emerald-xrpl-escrow-work",
        (
            ToolStep(
                "emerald_xrpl_escrow_create",
                params=(
                    "destination",
                    "amount",
                    "work_order_id",
                    "wallet_ref",
                    "request_id",
                    "currency",
                    "fulfillment",
                    "cancel_after",
                    "execute",
                    "confirmation",
                ),
                result=(
                    "executed",
                    "plan_digest",
                    "fee_drops",
                    "ledger_result",
                    "hash",
                ),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_escrow_status",
                params=("owner", "condition"),
                result=("escrow", "cancel_available_at", "cancelable"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_escrow_release",
                params=(
                    "owner",
                    "offer_sequence",
                    "condition",
                    "fulfillment",
                    "wallet_ref",
                    "request_id",
                    "execute",
                    "confirmation",
                ),
                result=(
                    "executed",
                    "plan_digest",
                    "fee_drops",
                    "ledger_result",
                    "hash",
                ),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_escrow_refuse",
                params=(
                    "owner",
                    "offer_sequence",
                    "condition",
                    "wallet_ref",
                    "request_id",
                    "execute",
                    "confirmation",
                ),
                result=(
                    "escrow",
                    "cancel_available_at",
                    "cancelable",
                    "executed",
                    "plan_digest",
                ),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_audit_trail",
                params=("address",),
                result=("entries",),
                refusals=_REFUSALS,
            ),
        ),
        description="Pay for work through an escrow: create, check, release on acceptance or refuse.",
    ),
    ToolUseContract(
        "emerald-xrpl-spend-check",
        (
            ToolStep(
                "emerald_xrpl_wallet_load",
                params=("wallet_ref",),
                result=("wallet_ref", "address"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_spend_status",
                params=("address",),
                result=("halted", "breaker_open", "network", "limits"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_audit_trail",
                params=("address",),
                result=("entries",),
                refusals=_REFUSALS,
            ),
        ),
        description="Report the spend limits, the halt state and the attributed transactions of a wallet.",
    ),
    ToolUseContract(
        "emerald-x402-purchase",
        (
            ToolStep(
                "emerald_x402_preview",
                params=(
                    "resource",
                    "max_amount",
                    "method",
                    "currency",
                    "chain",
                    "wallet_ref",
                    "execute",
                    "confirmation",
                ),
                result=("paid", "status", "price"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_spend_status",
                params=("address",),
                result=("halted", "breaker_open", "network", "limits"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_x402_pay",
                params=(
                    "resource",
                    "max_amount",
                    "method",
                    "currency",
                    "chain",
                    "wallet_ref",
                    "execute",
                    "confirmation",
                ),
                result=("paid", "status", "price", "settlement", "hash", "payment_id"),
                refusals=_REFUSALS,
            ),
        ),
        description="Buy a resource behind an HTTP 402 paywall within the caller's maximum and the shared limits.",
    ),
    ToolUseContract(
        "emerald-x402-spend-check",
        (
            ToolStep(
                "emerald_x402_preview",
                params=(
                    "resource",
                    "max_amount",
                    "method",
                    "currency",
                    "chain",
                    "wallet_ref",
                    "execute",
                    "confirmation",
                ),
                result=("paid", "status", "price"),
                refusals=_REFUSALS,
            ),
            ToolStep(
                "emerald_xrpl_spend_status",
                params=("address",),
                result=("halted", "breaker_open", "network", "limits"),
                refusals=_REFUSALS,
            ),
        ),
        description="Read the price of a paywalled resource and compare it with the spend limits.",
    ),
    ToolUseContract(
        "emerald-record-account-value",
        (
            ToolStep(
                "emerald_exchange_get_account_valuation",
                params=(
                    "tenant_id",
                    "mode",
                    "since",
                ),
                result=(
                    "records",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
        ),
        description="Record the active account's total value as a valuation record the return engine reads.",
    ),
    ToolUseContract(
        "emerald-record-benchmark-levels",
        (
            ToolStep(
                "emerald_exchange_get_benchmark_levels",
                params=(
                    "tenant_id",
                    "benchmark",
                    "symbol",
                    "start",
                    "end",
                    "timeframe",
                    "adjustment",
                    "feed",
                    "license_tag",
                    "mode",
                    "limit",
                    "page_token",
                    "since",
                    "session_scope",
                ),
                result=(
                    "records",
                    "next_page_token",
                    "checkpoint",
                ),
                refusals=(
                    Refusal(
                        "ACCESS_DENIED", "the credential lacks access to the operation"
                    ),
                    Refusal(
                        "INVALID_ARGUMENT", "the upstream system rejects the input"
                    ),
                    Refusal(
                        "BACKEND_MISMATCH",
                        "the active exchange backend is not the one the tool needs",
                    ),
                ),
            ),
        ),
        description="Record a bounded page of index bars as benchmark-level records the return engine reads.",
    ),
    ToolUseContract(
        task="emerald-screen-banking-risk",
        steps=(
            ToolStep(
                tool="emerald_banking_aml_screen",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_banking_capital_ratios",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_banking_expected_loss",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_banking_settlement_chain",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-read-crypto-markets",
        steps=(
            ToolStep(
                tool="emerald_crypto_funding_rates",
                params=(
                    "exchange_a",
                    "exchange_b",
                    "symbol",
                    "threshold",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_crypto_on_chain",
                params=(
                    "exchange_a",
                    "exchange_b",
                    "symbol",
                    "threshold",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_crypto_whale_alerts",
                params=(
                    "exchange_a",
                    "exchange_b",
                    "symbol",
                    "threshold",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_crypto_cointegration",
                params=(
                    "exchange_a",
                    "exchange_b",
                    "symbol",
                    "threshold",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_crypto_arb_scan",
                params=(
                    "exchange_a",
                    "exchange_b",
                    "symbol",
                    "threshold",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-debate-trade",
        steps=(
            ToolStep(
                tool="emerald_debate_start",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_debate_submit_argument",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_debate_record_round",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_debate_history",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_debate_risk_veto",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_debate_consensus",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-price-derivatives",
        steps=(
            ToolStep(
                tool="emerald_derivatives_implied_vol",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_derivatives_smile",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_derivatives_calibrate",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_derivatives_vol_arb",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-read-fundamentals",
        steps=(
            ToolStep(
                tool="emerald_fundamentals_filings",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_fundamentals_full_text_search",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_fundamentals_financials",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_fundamentals_standardize",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_fundamentals_mdna",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_fundamentals_risk_factors",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_fundamentals_forensic_screen",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-store-snapshot",
        steps=(
            ToolStep(
                tool="emerald_ingest_snapshot",
                params=(
                    "include_history",
                    "interval",
                    "period",
                    "symbols",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-keep-trading-journal",
        steps=(
            ToolStep(
                tool="emerald_journal_record_strategy_card",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_journal_record_sentiment",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_journal_record_geopolitical_risk",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-test-market-making",
        steps=(
            ToolStep(
                tool="emerald_market_making_quote",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_market_making_fee",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_market_making_backtest",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_market_making_validate",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_market_making_pbo",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_market_making_brier",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_market_making_forensic",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-place-order",
        steps=(
            ToolStep(
                tool="emerald_orders_submit",
                params=(
                    "confirm",
                    "limit_price",
                    "order_id",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                    Refusal(
                        code="LIVE_CLOSED",
                        when="the backend or the rail is not in paper or test mode",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_orders_status",
                params=(
                    "limit_price",
                    "order_id",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_orders_cancel",
                params=(
                    "limit_price",
                    "order_id",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-halt-trading",
        steps=(
            ToolStep(
                tool="emerald_orders_halt",
                params=(
                    "idempotency_key",
                    "reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_payments_halt",
                params=(
                    "idempotency_key",
                    "reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_halt",
                params=(
                    "idempotency_key",
                    "reason",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_orders_resume",
                params=("confirm",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-send-payment",
        steps=(
            ToolStep(
                tool="emerald_payments_get_balance",
                params=(
                    "currency",
                    "live",
                    "rail",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_payments_get_spend_limits",
                params=("currency",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_payments_list_pending_approvals",
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_payments_send",
                params=(
                    "amount",
                    "confirm",
                    "currency",
                    "live",
                    "rail",
                    "request_id",
                    "to",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                    Refusal(
                        code="LIVE_CLOSED",
                        when="the backend or the rail is not in paper or test mode",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_payments_get_payment",
                params=("payment_id",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_payments_list_payments",
                params=("limit",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-compare-prediction-books",
        steps=(
            ToolStep(
                tool="emerald_prediction_markets_fetch_kalshi_orderbook",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_prediction_markets_fetch_polymarket_orderbook",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_prediction_markets_evaluate_event_arbitrage",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_prediction_markets_fetch_open_meteo_ensemble",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-check-risk",
        steps=(
            ToolStep(
                tool="emerald_risk_status",
                params=(
                    "b",
                    "cost",
                    "daily_pnl",
                    "fraction",
                    "historical_returns_json",
                    "losses",
                    "n_simulations",
                    "p",
                    "seed",
                    "win_loss_ratio",
                    "win_rate",
                    "wins",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_risk_limits",
                params=(
                    "b",
                    "cost",
                    "daily_pnl",
                    "fraction",
                    "historical_returns_json",
                    "losses",
                    "n_simulations",
                    "p",
                    "seed",
                    "win_loss_ratio",
                    "win_rate",
                    "wins",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_risk_daily_loss_check",
                params=(
                    "b",
                    "cost",
                    "daily_pnl",
                    "fraction",
                    "historical_returns_json",
                    "losses",
                    "n_simulations",
                    "p",
                    "seed",
                    "win_loss_ratio",
                    "win_rate",
                    "wins",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_risk_drawdown_check",
                params=(
                    "b",
                    "cost",
                    "daily_pnl",
                    "fraction",
                    "historical_returns_json",
                    "losses",
                    "n_simulations",
                    "p",
                    "seed",
                    "win_loss_ratio",
                    "win_rate",
                    "wins",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_risk_kelly",
                params=(
                    "b",
                    "cost",
                    "daily_pnl",
                    "fraction",
                    "historical_returns_json",
                    "losses",
                    "n_simulations",
                    "p",
                    "seed",
                    "win_loss_ratio",
                    "win_rate",
                    "wins",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_risk_bayesian_kelly",
                params=(
                    "b",
                    "cost",
                    "daily_pnl",
                    "fraction",
                    "historical_returns_json",
                    "losses",
                    "n_simulations",
                    "p",
                    "seed",
                    "win_loss_ratio",
                    "win_rate",
                    "wins",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_risk_empirical_kelly",
                params=(
                    "b",
                    "cost",
                    "daily_pnl",
                    "fraction",
                    "historical_returns_json",
                    "losses",
                    "n_simulations",
                    "p",
                    "seed",
                    "win_loss_ratio",
                    "win_rate",
                    "wins",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-read-signals",
        steps=(
            ToolStep(
                tool="emerald_signals_regime",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_signals_alpha",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_signals_fuse",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_signals_pattern_classify",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_signals_distribution_shift",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_signals_insider_equilibrium",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_signals_surveillance",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_signals_profit_attribution",
                params=(
                    "asset_class",
                    "signals_json",
                    "ticker",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_statarb_dynamic_beta",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_statarb_ou_signal",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-manage-strategy",
        steps=(
            ToolStep(
                tool="emerald_strategy_list",
                params=(
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_strategy_backtest",
                params=(
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_strategy_export",
                params=(
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_strategy_promote",
                params=(
                    "confirm",
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-profile-wallets",
        steps=(
            ToolStep(
                tool="emerald_wallet_intel_wallet_profile",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_wallet_intel_rank_wallets",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_wallet_intel_smart_money_convergence",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_wallet_intel_exit_behavior",
                params=("params_json",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-trade-xrpl",
        steps=(
            ToolStep(
                tool="emerald_xrpl_account_info",
                params=("address",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_balances",
                params=("address",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_book_offers",
                params=(
                    "limit",
                    "taker_gets",
                    "taker_pays",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_offer_create",
                params=(
                    "confirm",
                    "confirmation",
                    "execute",
                    "market",
                    "request_id",
                    "taker_gets",
                    "taker_pays",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                    Refusal(
                        code="LIVE_CLOSED",
                        when="the backend or the rail is not in paper or test mode",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_offers",
                params=("address",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_offer_cancel",
                params=(
                    "confirm",
                    "confirmation",
                    "execute",
                    "offer_sequence",
                    "request_id",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_amm_swap",
                params=(
                    "confirm",
                    "confirmation",
                    "deliver",
                    "execute",
                    "market",
                    "request_id",
                    "send_max",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                    Refusal(
                        code="LIVE_CLOSED",
                        when="the backend or the rail is not in paper or test mode",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-manage-xrpl-trust",
        steps=(
            ToolStep(
                tool="emerald_xrpl_trust_set",
                params=(
                    "confirm",
                    "confirmation",
                    "currency",
                    "execute",
                    "issuer",
                    "limit",
                    "request_id",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_trust_raise",
                params=(
                    "confirm",
                    "confirmation",
                    "currency",
                    "execute",
                    "issuer",
                    "limit",
                    "request_id",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_trust_remove",
                params=(
                    "confirm",
                    "confirmation",
                    "currency",
                    "execute",
                    "issuer",
                    "request_id",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-manage-xrpl-wallet",
        steps=(
            ToolStep(
                tool="emerald_xrpl_wallet_create",
                params=(
                    "confirm",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_sign",
                params=(
                    "confirm",
                    "confirmation",
                    "preview",
                    "tx",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                ),
            ),
            ToolStep(
                tool="emerald_xrpl_escrows",
                params=("address",),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-check-x402-skill",
        steps=(
            ToolStep(
                tool="emerald_x402_skill_freshness",
                params=(
                    "chain",
                    "confirmation",
                    "currency",
                    "execute",
                    "max_amount",
                    "method",
                    "resource",
                    "wallet_ref",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="NOT_FOUND",
                        when="the requested record does not exist",
                    ),
                ),
            ),
        ),
    ),
    ToolUseContract(
        task="emerald-apply-wallet-operation",
        steps=(
            ToolStep(
                tool="wallet_operation_apply",
                params=(
                    "confirm",
                    "dry_run",
                    "wallet_envelope",
                ),
                result=("result",),
                refusals=(
                    Refusal(
                        code="ACCESS_DENIED",
                        when="the credential lacks access to the operation",
                    ),
                    Refusal(
                        code="INVALID_ARGUMENT",
                        when="the upstream system rejects the input",
                    ),
                    Refusal(
                        code="CONFIRMATION_REQUIRED",
                        when="the caller has not confirmed the destructive call",
                    ),
                    Refusal(
                        code="LIVE_CLOSED",
                        when="the backend or the rail is not in paper or test mode",
                    ),
                ),
            ),
        ),
    ),
)

LINKS = (
    SurfaceLink(
        "emerald-list-backends",
        tools=("emerald_exchange_exchanges",),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=(
            "emerald-exchange-market-data",
            "emerald-exchange-operations",
        ),
    ),
    SurfaceLink(
        "emerald-read-account",
        tools=(
            "emerald_exchange_exchanges",
            "emerald_exchange_get_account",
            "emerald_exchange_get_positions",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-trading-desk",
            "emerald-exchange-portfolio-accountant",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-quote-symbol",
        tools=("emerald_exchange_get_quote",),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-read-bars",
        tools=("emerald_exchange_get_historical",),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-read-stock-bars",
        tools=(
            "emerald_exchange_get_stock_quote",
            "emerald_exchange_get_stock_bars",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-stock-reference",),
    ),
    SurfaceLink(
        "emerald-read-stock-events",
        tools=(
            "emerald_exchange_get_stock_news",
            "emerald_exchange_get_stock_dividends",
            "emerald_exchange_get_company_records",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-stock-reference",),
    ),
    SurfaceLink(
        "emerald-read-exchange-candles",
        tools=(
            "emerald_exchange_exchanges",
            "emerald_exchange_get_exchange_history",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-multi-asset",),
    ),
    SurfaceLink(
        "emerald-read-multi-asset",
        tools=("emerald_exchange_get_multi_asset_records",),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-multi-asset",),
    ),
    SurfaceLink(
        "emerald-snapshot-account",
        tools=(
            "emerald_exchange_get_account_snapshot",
            "emerald_exchange_get_account_positions",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-portfolio-accountant",
        ),
        skills=(
            "emerald-exchange-account-intake",
            "emerald-exchange-kg-ingestion",
        ),
    ),
    SurfaceLink(
        "emerald-import-statement",
        tools=(
            "emerald_exchange_get_account",
            "emerald_exchange_get_csv_activities",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-portfolio-accountant",
        ),
        skills=(
            "emerald-exchange-account-intake",
            "emerald-exchange-kg-ingestion",
        ),
    ),
    SurfaceLink(
        "emerald-check-order",
        tools=(
            "emerald_exchange_get_order_status",
            "emerald_exchange_get_positions",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-order-execution",),
    ),
    SurfaceLink(
        "emerald-read-prediction-markets",
        tools=(
            "emerald_exchange_list_markets",
            "emerald_exchange_search_markets",
            "emerald_exchange_get_market",
        ),
        prompts=("emerald-exchange-operator", "emerald-exchange-market-data-analyst"),
        skills=("emerald-exchange-prediction-markets",),
    ),
    SurfaceLink(
        "emerald-read-prediction-events",
        tools=(
            "emerald_exchange_list_events",
            "emerald_exchange_search_events",
            "emerald_exchange_get_event",
        ),
        prompts=("emerald-exchange-operator", "emerald-exchange-market-data-analyst"),
        skills=("emerald-exchange-prediction-markets",),
    ),
    SurfaceLink(
        "emerald-read-orders",
        tools=(
            "emerald_exchange_list_orders",
            "emerald_exchange_search_orders",
            "emerald_exchange_get_order",
        ),
        prompts=("emerald-exchange-operator", "emerald-exchange-trading-desk"),
        skills=("emerald-exchange-order-execution",),
    ),
    SurfaceLink(
        "emerald-xrpl-send-payment",
        tools=(
            "emerald_xrpl_wallet_load",
            "emerald_xrpl_trust_get",
            "emerald_xrpl_spend_status",
            "emerald_xrpl_send_xrp",
            "emerald_xrpl_send_rlusd",
        ),
        prompts=("xrpl_payment",),
        skills=(
            "emerald-exchange-xrpl-payments",
            "emerald-exchange-xrpl-agent-wallet",
            "emerald-exchange-payments",
        ),
    ),
    SurfaceLink(
        "emerald-xrpl-escrow-work",
        tools=(
            "emerald_xrpl_escrow_create",
            "emerald_xrpl_escrow_status",
            "emerald_xrpl_escrow_release",
            "emerald_xrpl_escrow_refuse",
            "emerald_xrpl_audit_trail",
        ),
        prompts=("xrpl_escrow_work",),
        skills=("emerald-exchange-xrpl-payments",),
    ),
    SurfaceLink(
        "emerald-xrpl-spend-check",
        tools=(
            "emerald_xrpl_wallet_load",
            "emerald_xrpl_spend_status",
            "emerald_xrpl_audit_trail",
        ),
        prompts=("xrpl_spending_limit_check",),
        skills=("emerald-exchange-xrpl-agent-wallet", "emerald-exchange-xrpl-trading"),
    ),
    SurfaceLink(
        "emerald-x402-purchase",
        tools=("emerald_x402_preview", "emerald_x402_pay", "emerald_xrpl_spend_status"),
        prompts=("x402_purchase",),
        skills=("emerald-exchange-payments",),
    ),
    SurfaceLink(
        "emerald-x402-spend-check",
        tools=("emerald_x402_preview", "emerald_xrpl_spend_status"),
        prompts=("x402_spending_limit_check",),
        skills=("emerald-exchange-payments",),
    ),
    SurfaceLink(
        "emerald-record-account-value",
        tools=("emerald_exchange_get_account_valuation",),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-portfolio-accountant",
        ),
        skills=("emerald-exchange-performance-records",),
    ),
    SurfaceLink(
        "emerald-record-benchmark-levels",
        tools=("emerald_exchange_get_benchmark_levels",),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-performance-records",),
    ),
    SurfaceLink(
        "emerald-review-dca-knowledge",
        tools=("emerald_exchange_get_quote",),
        skills=("emerald-exchange-dca",),
    ),
    SurfaceLink(
        task="emerald-screen-banking-risk",
        tools=(
            "emerald_banking_aml_screen",
            "emerald_banking_capital_ratios",
            "emerald_banking_expected_loss",
            "emerald_banking_settlement_chain",
        ),
        prompts=("emerald-exchange-operator",),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-read-crypto-markets",
        tools=(
            "emerald_crypto_funding_rates",
            "emerald_crypto_on_chain",
            "emerald_crypto_whale_alerts",
            "emerald_crypto_cointegration",
            "emerald_crypto_arb_scan",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-debate-trade",
        tools=(
            "emerald_debate_start",
            "emerald_debate_submit_argument",
            "emerald_debate_record_round",
            "emerald_debate_history",
            "emerald_debate_risk_veto",
            "emerald_debate_consensus",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-price-derivatives",
        tools=(
            "emerald_derivatives_implied_vol",
            "emerald_derivatives_smile",
            "emerald_derivatives_calibrate",
            "emerald_derivatives_vol_arb",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-read-fundamentals",
        tools=(
            "emerald_fundamentals_filings",
            "emerald_fundamentals_full_text_search",
            "emerald_fundamentals_financials",
            "emerald_fundamentals_standardize",
            "emerald_fundamentals_mdna",
            "emerald_fundamentals_risk_factors",
            "emerald_fundamentals_forensic_screen",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=(
            "emerald-exchange-operations",
            "emerald-exchange-stock-reference",
        ),
    ),
    SurfaceLink(
        task="emerald-store-snapshot",
        tools=("emerald_ingest_snapshot",),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-portfolio-accountant",
        ),
        skills=(
            "emerald-exchange-operations",
            "emerald-exchange-kg-ingestion",
        ),
    ),
    SurfaceLink(
        task="emerald-keep-trading-journal",
        tools=(
            "emerald_journal_record_strategy_card",
            "emerald_journal_record_sentiment",
            "emerald_journal_record_geopolitical_risk",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-test-market-making",
        tools=(
            "emerald_market_making_quote",
            "emerald_market_making_fee",
            "emerald_market_making_backtest",
            "emerald_market_making_validate",
            "emerald_market_making_pbo",
            "emerald_market_making_brier",
            "emerald_market_making_forensic",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-place-order",
        tools=(
            "emerald_orders_submit",
            "emerald_orders_status",
            "emerald_orders_cancel",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-halt-trading",
        tools=(
            "emerald_orders_halt",
            "emerald_payments_halt",
            "emerald_xrpl_halt",
            "emerald_orders_resume",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-send-payment",
        tools=(
            "emerald_payments_get_balance",
            "emerald_payments_get_spend_limits",
            "emerald_payments_list_pending_approvals",
            "emerald_payments_send",
            "emerald_payments_get_payment",
            "emerald_payments_list_payments",
        ),
        skills=("emerald-exchange-payments",),
    ),
    SurfaceLink(
        task="emerald-compare-prediction-books",
        tools=(
            "emerald_prediction_markets_fetch_kalshi_orderbook",
            "emerald_prediction_markets_fetch_polymarket_orderbook",
            "emerald_prediction_markets_evaluate_event_arbitrage",
            "emerald_prediction_markets_fetch_open_meteo_ensemble",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-prediction-markets",),
    ),
    SurfaceLink(
        task="emerald-check-risk",
        tools=(
            "emerald_risk_status",
            "emerald_risk_limits",
            "emerald_risk_daily_loss_check",
            "emerald_risk_drawdown_check",
            "emerald_risk_kelly",
            "emerald_risk_bayesian_kelly",
            "emerald_risk_empirical_kelly",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-read-signals",
        tools=(
            "emerald_signals_regime",
            "emerald_signals_alpha",
            "emerald_signals_fuse",
            "emerald_signals_pattern_classify",
            "emerald_signals_distribution_shift",
            "emerald_signals_insider_equilibrium",
            "emerald_signals_surveillance",
            "emerald_signals_profit_attribution",
            "emerald_statarb_dynamic_beta",
            "emerald_statarb_ou_signal",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-manage-strategy",
        tools=(
            "emerald_strategy_list",
            "emerald_strategy_backtest",
            "emerald_strategy_export",
            "emerald_strategy_promote",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-profile-wallets",
        tools=(
            "emerald_wallet_intel_wallet_profile",
            "emerald_wallet_intel_rank_wallets",
            "emerald_wallet_intel_smart_money_convergence",
            "emerald_wallet_intel_exit_behavior",
        ),
        prompts=(
            "emerald-exchange-operator",
            "emerald-exchange-market-data-analyst",
        ),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="emerald-trade-xrpl",
        tools=(
            "emerald_xrpl_account_info",
            "emerald_xrpl_balances",
            "emerald_xrpl_book_offers",
            "emerald_xrpl_offer_create",
            "emerald_xrpl_offers",
            "emerald_xrpl_offer_cancel",
            "emerald_xrpl_amm_swap",
        ),
        prompts=("xrpl_spending_limit_check",),
        skills=("emerald-exchange-xrpl-trading",),
    ),
    SurfaceLink(
        task="emerald-manage-xrpl-trust",
        tools=(
            "emerald_xrpl_trust_set",
            "emerald_xrpl_trust_raise",
            "emerald_xrpl_trust_remove",
        ),
        prompts=("xrpl_payment",),
        skills=("emerald-exchange-xrpl-agent-wallet",),
    ),
    SurfaceLink(
        task="emerald-manage-xrpl-wallet",
        tools=(
            "emerald_xrpl_wallet_create",
            "emerald_xrpl_sign",
            "emerald_xrpl_escrows",
        ),
        prompts=(
            "xrpl_payment",
            "xrpl_escrow_work",
        ),
        skills=(
            "emerald-exchange-xrpl-agent-wallet",
            "emerald-exchange-xrpl-payments",
        ),
    ),
    SurfaceLink(
        task="emerald-check-x402-skill",
        tools=("emerald_x402_skill_freshness",),
        prompts=("x402_purchase",),
        skills=("emerald-exchange-payments",),
    ),
    SurfaceLink(
        task="emerald-apply-wallet-operation",
        tools=("wallet_operation_apply",),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        task="x402-agentic-wallet",
        tools=(
            "emerald_wallet_intel_exit_behavior",
            "emerald_wallet_intel_rank_wallets",
            "emerald_wallet_intel_smart_money_convergence",
            "emerald_wallet_intel_wallet_profile",
            "emerald_x402_pay",
            "emerald_x402_preview",
            "emerald_x402_skill_freshness",
            "emerald_xrpl_wallet_create",
            "emerald_xrpl_wallet_load",
        ),
        skills=("x402-agentic-wallet",),
    ),
)

LOCATIONS = (
    DataLocation(
        "emerald-market",
        (
            "Quote",
            "MarketBar",
            "Instrument",
        ),
        "exchange-backend",
        "emerald_exchange_get_quote",
        store="",
        route_param="symbol",
        federation_key="symbol",
    ),
    DataLocation(
        "emerald-account",
        (
            "Account",
            "Position",
        ),
        "alpaca-account",
        "emerald_exchange_get_account_snapshot",
        store="",
        route_param="",
        federation_key="account_id",
    ),
    DataLocation(
        "emerald-orders",
        ("Trade",),
        "exchange-backend",
        "emerald_exchange_get_order_status",
        store="",
        route_param="order_id",
        federation_key="order_id",
    ),
    DataLocation(
        "emerald-stock-reference",
        (
            "Quote",
            "MarketBar",
        ),
        "alpaca-market-data",
        "emerald_exchange_get_stock_bars",
        store="",
        route_param="symbol",
        federation_key="symbol",
    ),
    DataLocation(
        "emerald-multi-asset",
        ("MarketDataSource",),
        "multi-asset-providers",
        "emerald_exchange_get_multi_asset_records",
        store="",
        route_param="kind",
        federation_key="",
    ),
    DataLocation(
        "emerald-prediction-markets",
        ("Market", "Event"),
        "prediction-market-venues",
        "emerald_exchange_list_markets",
        store="",
        route_param="venue",
        federation_key="market_id",
    ),
    DataLocation(
        "emerald-xrpl-ledger",
        ("XrplTransaction", "XrplPayment", "XrplEscrow", "XrplTrustLine"),
        "xrpl-ledger",
        "emerald_xrpl_audit_trail",
        store="",
        route_param="address",
        federation_key="hash",
    ),
    DataLocation(
        "emerald-x402-resources",
        ("XrplPayment",),
        "x402-paywalled-resource",
        "emerald_x402_preview",
        store="",
        route_param="resource",
        federation_key="payment_id",
    ),
    DataLocation(
        "emerald-account-valuation",
        ("Activity",),
        "alpaca-account-valuations",
        "emerald_exchange_get_account_valuation",
        store="",
        route_param="",
        federation_key="account_id",
    ),
    DataLocation(
        "emerald-benchmark-levels",
        ("Activity",),
        "alpaca-benchmark-levels",
        "emerald_exchange_get_benchmark_levels",
        store="",
        route_param="benchmark",
        federation_key="benchmark",
    ),
)

ROLES = (
    BusinessRole(
        "market data analyst",
        tasks=(
            "emerald-list-backends",
            "emerald-quote-symbol",
            "emerald-read-bars",
            "emerald-read-stock-bars",
            "emerald-read-stock-events",
            "emerald-read-exchange-candles",
            "emerald-read-multi-asset",
            "emerald-record-benchmark-levels",
        ),
    ),
    BusinessRole(
        "portfolio accountant",
        tasks=(
            "emerald-read-account",
            "emerald-snapshot-account",
            "emerald-import-statement",
            "emerald-record-account-value",
        ),
    ),
    BusinessRole(
        "trading desk",
        tasks=(
            "emerald-read-account",
            "emerald-check-order",
            "emerald-quote-symbol",
        ),
    ),
    BusinessRole(
        "xrpl payments operator",
        tasks=(
            "emerald-xrpl-send-payment",
            "emerald-xrpl-escrow-work",
            "emerald-xrpl-spend-check",
        ),
    ),
    BusinessRole(
        "x402 purchasing operator",
        tasks=(
            "emerald-x402-purchase",
            "emerald-x402-spend-check",
        ),
    ),
)


#: The reviewed effect of every served tool. ``write`` stays in this connector's
#: own state or our graph: the halts and the records. ``destructive`` moves
#: money, starts trading, lifts a halt, cancels or writes a wallet secret.
EFFECTS: dict[str, str] = {
    "emerald_banking_aml_screen": "read",
    "emerald_banking_capital_ratios": "read",
    "emerald_banking_expected_loss": "read",
    "emerald_banking_settlement_chain": "read",
    "emerald_crypto_arb_scan": "read",
    "emerald_crypto_cointegration": "read",
    "emerald_crypto_funding_rates": "read",
    "emerald_crypto_on_chain": "read",
    "emerald_crypto_whale_alerts": "read",
    "emerald_debate_consensus": "read",
    "emerald_debate_history": "read",
    "emerald_debate_record_round": "write",
    "emerald_debate_risk_veto": "read",
    "emerald_debate_start": "read",
    "emerald_debate_submit_argument": "read",
    "emerald_derivatives_calibrate": "read",
    "emerald_derivatives_implied_vol": "read",
    "emerald_derivatives_smile": "read",
    "emerald_derivatives_vol_arb": "read",
    "emerald_exchange_exchanges": "read",
    "emerald_exchange_get_account": "read",
    "emerald_exchange_get_account_positions": "read",
    "emerald_exchange_get_account_snapshot": "read",
    "emerald_exchange_get_account_valuation": "read",
    "emerald_exchange_get_benchmark_levels": "read",
    "emerald_exchange_get_company_records": "read",
    "emerald_exchange_get_csv_activities": "read",
    "emerald_exchange_get_event": "read",
    "emerald_exchange_get_exchange_history": "read",
    "emerald_exchange_get_historical": "read",
    "emerald_exchange_get_market": "read",
    "emerald_exchange_get_multi_asset_records": "read",
    "emerald_exchange_get_order": "read",
    "emerald_exchange_get_order_status": "read",
    "emerald_exchange_get_positions": "read",
    "emerald_exchange_get_quote": "read",
    "emerald_exchange_get_stock_bars": "read",
    "emerald_exchange_get_stock_dividends": "read",
    "emerald_exchange_get_stock_news": "read",
    "emerald_exchange_get_stock_quote": "read",
    "emerald_exchange_list_events": "read",
    "emerald_exchange_list_markets": "read",
    "emerald_exchange_list_orders": "read",
    "emerald_exchange_search_events": "read",
    "emerald_exchange_search_markets": "read",
    "emerald_exchange_search_orders": "read",
    "emerald_fundamentals_filings": "read",
    "emerald_fundamentals_financials": "read",
    "emerald_fundamentals_forensic_screen": "read",
    "emerald_fundamentals_full_text_search": "read",
    "emerald_fundamentals_mdna": "read",
    "emerald_fundamentals_risk_factors": "read",
    "emerald_fundamentals_standardize": "read",
    "emerald_ingest_snapshot": "write",
    "emerald_journal_record_geopolitical_risk": "write",
    "emerald_journal_record_sentiment": "write",
    "emerald_journal_record_strategy_card": "write",
    "emerald_market_making_backtest": "read",
    "emerald_market_making_brier": "read",
    "emerald_market_making_fee": "read",
    "emerald_market_making_forensic": "read",
    "emerald_market_making_pbo": "read",
    "emerald_market_making_quote": "read",
    "emerald_market_making_validate": "read",
    "emerald_orders_cancel": "destructive",
    "emerald_orders_halt": "write",
    "emerald_orders_resume": "destructive",
    "emerald_orders_status": "read",
    "emerald_orders_submit": "destructive",
    "emerald_payments_get_balance": "read",
    "emerald_payments_get_payment": "read",
    "emerald_payments_get_spend_limits": "read",
    "emerald_payments_halt": "write",
    "emerald_payments_list_payments": "read",
    "emerald_payments_list_pending_approvals": "read",
    "emerald_payments_send": "destructive",
    "emerald_prediction_markets_evaluate_event_arbitrage": "read",
    "emerald_prediction_markets_fetch_kalshi_orderbook": "read",
    "emerald_prediction_markets_fetch_open_meteo_ensemble": "read",
    "emerald_prediction_markets_fetch_polymarket_orderbook": "read",
    "emerald_risk_bayesian_kelly": "read",
    "emerald_risk_daily_loss_check": "write",
    "emerald_risk_drawdown_check": "write",
    "emerald_risk_empirical_kelly": "read",
    "emerald_risk_kelly": "read",
    "emerald_risk_limits": "read",
    "emerald_risk_status": "read",
    "emerald_signals_alpha": "read",
    "emerald_signals_distribution_shift": "read",
    "emerald_signals_fuse": "read",
    "emerald_signals_insider_equilibrium": "read",
    "emerald_signals_pattern_classify": "read",
    "emerald_signals_profit_attribution": "read",
    "emerald_signals_regime": "read",
    "emerald_signals_surveillance": "write",
    "emerald_statarb_dynamic_beta": "read",
    "emerald_statarb_ou_signal": "read",
    "emerald_strategy_backtest": "write",
    "emerald_strategy_export": "read",
    "emerald_strategy_list": "read",
    "emerald_strategy_promote": "destructive",
    "emerald_wallet_intel_exit_behavior": "read",
    "emerald_wallet_intel_rank_wallets": "read",
    "emerald_wallet_intel_smart_money_convergence": "read",
    "emerald_wallet_intel_wallet_profile": "read",
    "emerald_x402_pay": "destructive",
    "emerald_x402_preview": "read",
    "emerald_x402_skill_freshness": "read",
    "emerald_xrpl_account_info": "read",
    "emerald_xrpl_amm_swap": "destructive",
    "emerald_xrpl_audit_trail": "read",
    "emerald_xrpl_balances": "read",
    "emerald_xrpl_book_offers": "read",
    "emerald_xrpl_escrow_create": "destructive",
    "emerald_xrpl_escrow_refuse": "destructive",
    "emerald_xrpl_escrow_release": "destructive",
    "emerald_xrpl_escrow_status": "read",
    "emerald_xrpl_escrows": "read",
    "emerald_xrpl_halt": "write",
    "emerald_xrpl_offer_cancel": "destructive",
    "emerald_xrpl_offer_create": "destructive",
    "emerald_xrpl_offers": "read",
    "emerald_xrpl_send_rlusd": "destructive",
    "emerald_xrpl_send_xrp": "destructive",
    "emerald_xrpl_sign": "destructive",
    "emerald_xrpl_spend_status": "read",
    "emerald_xrpl_trust_get": "read",
    "emerald_xrpl_trust_raise": "destructive",
    "emerald_xrpl_trust_remove": "destructive",
    "emerald_xrpl_trust_set": "destructive",
    "emerald_xrpl_wallet_create": "destructive",
    "emerald_xrpl_wallet_load": "read",
    "wallet_operation_apply": "destructive",
}
