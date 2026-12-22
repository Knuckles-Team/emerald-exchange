"""Surface contracts: tool use, links, data locations and business roles."""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
    UpstreamTool,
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


UPSTREAM_TOOLS = (
    UpstreamTool(
        "emerald_xrpl",
        "wallet_load",
        "Resolve a wallet reference to its address. No seed or key is returned.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {"wallet_ref": {"type": "string"}},
            "required": ["wallet_ref"],
        },
        destructive=False,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "send_xrp",
        "Preview or send XRP (decimal string). Executes only with a confirmation of the preview's plan_digest.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "destination": {"type": "string"},
                "amount": {"type": "string"},
                "wallet_ref": {"type": "string"},
                "request_id": {"type": "string"},
                "execute": {"default": False, "type": "boolean"},
                "confirmation": {
                    "anyOf": [
                        {"additionalProperties": True, "type": "object"},
                        {"type": "null"},
                    ],
                    "default": None,
                },
            },
            "required": ["destination", "amount", "wallet_ref", "request_id"],
        },
        destructive=True,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "send_rlusd",
        "Preview or send RLUSD (decimal string); the destination needs the issuer trust line.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "destination": {"type": "string"},
                "amount": {"type": "string"},
                "wallet_ref": {"type": "string"},
                "request_id": {"type": "string"},
                "execute": {"default": False, "type": "boolean"},
                "confirmation": {
                    "anyOf": [
                        {"additionalProperties": True, "type": "object"},
                        {"type": "null"},
                    ],
                    "default": None,
                },
            },
            "required": ["destination", "amount", "wallet_ref", "request_id"],
        },
        destructive=True,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "trust_get",
        "Limit and balance per issuer and currency for one account.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "address": {"type": "string"},
                "issuer": {"default": "", "type": "string"},
            },
            "required": ["address"],
        },
        destructive=False,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "escrow_create",
        "Lock XRP against a work order. Pass the preview's replay values back when executing.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "destination": {"type": "string"},
                "amount": {"type": "string"},
                "work_order_id": {"type": "string"},
                "wallet_ref": {"type": "string"},
                "request_id": {"type": "string"},
                "currency": {"default": "XRP", "type": "string"},
                "fulfillment": {"default": "", "type": "string"},
                "cancel_after": {"default": 0, "type": "integer"},
                "execute": {"default": False, "type": "boolean"},
                "confirmation": {
                    "anyOf": [
                        {"additionalProperties": True, "type": "object"},
                        {"type": "null"},
                    ],
                    "default": None,
                },
            },
            "required": [
                "destination",
                "amount",
                "work_order_id",
                "wallet_ref",
                "request_id",
            ],
        },
        destructive=True,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "escrow_release",
        "Release an escrow on acceptance with the fulfillment.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "owner": {"type": "string"},
                "offer_sequence": {"type": "integer"},
                "condition": {"type": "string"},
                "fulfillment": {"type": "string"},
                "wallet_ref": {"type": "string"},
                "request_id": {"type": "string"},
                "execute": {"default": False, "type": "boolean"},
                "confirmation": {
                    "anyOf": [
                        {"additionalProperties": True, "type": "object"},
                        {"type": "null"},
                    ],
                    "default": None,
                },
            },
            "required": [
                "owner",
                "offer_sequence",
                "condition",
                "fulfillment",
                "wallet_ref",
                "request_id",
            ],
        },
        destructive=True,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "escrow_refuse",
        "Record a refusal and report when the escrow can be cancelled; cancels once CancelAfter has passed.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "owner": {"type": "string"},
                "offer_sequence": {"type": "integer"},
                "condition": {"type": "string"},
                "wallet_ref": {"type": "string"},
                "request_id": {"type": "string"},
                "execute": {"default": False, "type": "boolean"},
                "confirmation": {
                    "anyOf": [
                        {"additionalProperties": True, "type": "object"},
                        {"type": "null"},
                    ],
                    "default": None,
                },
            },
            "required": [
                "owner",
                "offer_sequence",
                "condition",
                "wallet_ref",
                "request_id",
            ],
        },
        destructive=True,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "escrow_status",
        "The escrow object, its cancel-after time and whether it is cancelable now.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "owner": {"type": "string"},
                "condition": {"type": "string"},
            },
            "required": ["owner", "condition"],
        },
        destructive=False,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "audit_trail",
        "Attributed transactions of one address: hash, tag, agent, request and ledger index.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {"address": {"type": "string"}},
            "required": ["address"],
        },
        destructive=False,
    ),
    UpstreamTool(
        "emerald_xrpl",
        "spend_status",
        "Limits, the trailing 24-hour totals from the ledger trail, and the halt state.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {"address": {"type": "string"}},
            "required": ["address"],
        },
        destructive=False,
    ),
    UpstreamTool(
        "emerald_x402",
        "preview",
        "Preview (emerald_x402). Buy a resource behind an HTTP 402 paywall.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "resource": {"default": "", "type": "string"},
                "max_amount": {"default": "", "type": "string"},
                "method": {"default": "GET", "type": "string"},
                "currency": {"default": "RLUSD", "type": "string"},
                "chain": {"default": "xrpl", "type": "string"},
                "wallet_ref": {"default": "", "type": "string"},
                "execute": {"default": False, "type": "boolean"},
                "confirmation": {
                    "anyOf": [
                        {"additionalProperties": True, "type": "object"},
                        {"type": "null"},
                    ],
                    "default": None,
                },
            },
        },
        destructive=False,
    ),
    UpstreamTool(
        "emerald_x402",
        "pay",
        "Pay (emerald_x402). Buy a resource behind an HTTP 402 paywall.",
        {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "resource": {"default": "", "type": "string"},
                "max_amount": {"default": "", "type": "string"},
                "method": {"default": "GET", "type": "string"},
                "currency": {"default": "RLUSD", "type": "string"},
                "chain": {"default": "xrpl", "type": "string"},
                "wallet_ref": {"default": "", "type": "string"},
                "execute": {"default": False, "type": "boolean"},
                "confirmation": {
                    "anyOf": [
                        {"additionalProperties": True, "type": "object"},
                        {"type": "null"},
                    ],
                    "default": None,
                },
            },
        },
        destructive=False,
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
