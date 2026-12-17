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
        "emerald-bank-risk-checks",
        (
            ToolStep(
                "emerald_banking_aml_screen",
                params=("params_json",),
                result=("error",),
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
                "emerald_banking_capital_ratios",
                params=("params_json",),
                result=("error",),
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
                "emerald_banking_expected_loss",
                params=("params_json",),
                result=("error",),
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
                "emerald_banking_settlement_chain",
                params=("params_json",),
                result=("error",),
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
        description="Screen and size bank exposures: AML screening, capital ratios, expected loss and settlement chains.",
    ),
    ToolUseContract(
        "emerald-crypto-analysis",
        (
            ToolStep(
                "emerald_crypto_arb_scan",
                params=("exchange_a", "exchange_b", "symbol", "threshold"),
                result=(
                    "exchange_a",
                    "exchange_b",
                    "threshold",
                    "opportunities",
                    "note",
                    "error",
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
                "emerald_crypto_cointegration",
                params=("exchange_a", "exchange_b", "symbol", "threshold"),
                result=(
                    "symbol",
                    "is_cointegrated",
                    "p_value",
                    "half_life",
                    "note",
                    "error",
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
                "emerald_crypto_funding_rates",
                params=("exchange_a", "exchange_b", "symbol", "threshold"),
                result=("symbol", "funding_rate", "next_funding_time", "note", "error"),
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
                "emerald_crypto_on_chain",
                params=("exchange_a", "exchange_b", "symbol", "threshold"),
                result=(
                    "symbol",
                    "active_addresses_24h",
                    "transaction_volume_24h",
                    "note",
                    "error",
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
                "emerald_crypto_whale_alerts",
                params=("exchange_a", "exchange_b", "symbol", "threshold"),
                result=("alerts", "threshold_usd", "note", "error"),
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
        description="Read crypto market structure: funding rates, whale alerts, on-chain flows, arbitrage and cointegration.",
    ),
    ToolUseContract(
        "emerald-trade-debate",
        (
            ToolStep(
                "emerald_debate_consensus",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=(
                    "debate_id",
                    "consensus",
                    "bull_score",
                    "bear_score",
                    "note",
                    "error",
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
                "emerald_debate_history",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("debates", "note", "error"),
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
                "emerald_debate_record_round",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("error",),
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
                "emerald_debate_risk_veto",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("debate_id", "status", "veto_reason", "note", "error"),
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
                "emerald_debate_start",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("debate_id", "hypothesis", "rounds", "status", "note", "error"),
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
                "emerald_debate_submit_argument",
                params=(
                    "argument",
                    "debate_id",
                    "hypothesis",
                    "params_json",
                    "rounds",
                    "side",
                    "veto_reason",
                ),
                result=("debate_id", "side", "argument", "status", "note", "error"),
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
        description="Run a structured debate on a trade hypothesis and record arguments, a risk veto and the consensus.",
    ),
    ToolUseContract(
        "emerald-derivatives-analysis",
        (
            ToolStep(
                "emerald_derivatives_calibrate",
                params=("params_json",),
                result=("error",),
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
                "emerald_derivatives_implied_vol",
                params=("params_json",),
                result=("error",),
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
                "emerald_derivatives_smile",
                params=("params_json",),
                result=("error",),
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
                "emerald_derivatives_vol_arb",
                params=("params_json",),
                result=("handoff", "method", "error"),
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
        description="Analyse options: implied volatility, the smile, calibration and volatility arbitrage.",
    ),
    ToolUseContract(
        "emerald-fundamentals-research",
        (
            ToolStep(
                "emerald_fundamentals_filings",
                params=("params_json",),
                result=("error",),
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
                "emerald_fundamentals_financials",
                params=("params_json",),
                result=("error",),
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
                "emerald_fundamentals_forensic_screen",
                params=("params_json",),
                result=(
                    "ticker",
                    "periods",
                    "this_year",
                    "prior_year",
                    "forensic",
                    "error",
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
                "emerald_fundamentals_full_text_search",
                params=("params_json",),
                result=("error",),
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
                "emerald_fundamentals_mdna",
                params=("params_json",),
                result=("error",),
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
                "emerald_fundamentals_risk_factors",
                params=("params_json",),
                result=("error",),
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
                "emerald_fundamentals_standardize",
                params=("params_json",),
                result=("error",),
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
        description="Read company filings, financials, risk factors and management discussion, and screen for forensic flags.",
    ),
    ToolUseContract(
        "emerald-ingest-snapshot",
        (
            ToolStep(
                "emerald_ingest_snapshot",
                params=("include_history", "interval", "period", "symbols"),
                result=("error",),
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
        description="Capture a market snapshot of symbols into the knowledge graph.",
    ),
    ToolUseContract(
        "emerald-journal-record",
        (
            ToolStep(
                "emerald_journal_record_geopolitical_risk",
                params=("params_json",),
                result=("error",),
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
                "emerald_journal_record_sentiment",
                params=("params_json",),
                result=("error",),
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
                "emerald_journal_record_strategy_card",
                params=("params_json",),
                result=("error",),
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
        description="Record sentiment, geopolitical risk and strategy cards in the trading journal.",
    ),
    ToolUseContract(
        "emerald-market-making-analysis",
        (
            ToolStep(
                "emerald_market_making_backtest",
                params=("params_json",),
                result=(
                    "strategy_id",
                    "deflated_sharpe",
                    "hit_rate",
                    "pbo",
                    "priors_written",
                    "error",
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
                "emerald_market_making_brier",
                params=("params_json",),
                result=("error",),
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
                "emerald_market_making_fee",
                params=("params_json",),
                result=("handoff", "method", "error"),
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
                "emerald_market_making_forensic",
                params=("params_json",),
                result=("error",),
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
                "emerald_market_making_pbo",
                params=("params_json",),
                result=("error",),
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
                "emerald_market_making_quote",
                params=("params_json",),
                result=("symbol", "bid", "ask", "last", "volume", "error"),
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
                "emerald_market_making_validate",
                params=("params_json",),
                result=("error",),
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
        description="Quote, price fees, backtest and validate market-making strategies.",
    ),
    ToolUseContract(
        "emerald-guarded-orders",
        (
            ToolStep(
                "emerald_orders_cancel",
                params=(
                    "limit_price",
                    "order_id",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=("order_id", "cancelled", "error"),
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
                "emerald_orders_halt",
                params=(
                    "limit_price",
                    "order_id",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=("status", "message", "error"),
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
                "emerald_orders_resume",
                params=(
                    "limit_price",
                    "order_id",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=("status", "error"),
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
                "emerald_orders_status",
                params=(
                    "limit_price",
                    "order_id",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=("halted", "equity", "peak_equity", "exchange", "mode", "error"),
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
                "emerald_orders_submit",
                params=(
                    "confirmation",
                    "limit_price",
                    "mode",
                    "order_type",
                    "qty",
                    "side",
                    "symbol",
                ),
                result=(
                    "order_id",
                    "status",
                    "filled_qty",
                    "avg_price",
                    "fees",
                    "exchange",
                    "risk_check",
                    "risk_score",
                    "error",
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
        description="Submit, cancel and inspect orders through the risk guard, and halt or resume all trading.",
    ),
    ToolUseContract(
        "emerald-payments",
        (
            ToolStep(
                "emerald_payments_get_balance",
                params=("currency", "live", "rail"),
                result=("error",),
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
                "emerald_payments_get_payment",
                params=("payment_id",),
                result=("error",),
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
                "emerald_payments_get_spend_limits",
                params=("currency",),
                result=(
                    "max_position_pct",
                    "max_portfolio_drawdown_pct",
                    "max_daily_loss_pct",
                    "regime_shift_halt",
                    "require_human_approval_live",
                    "error",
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
                "emerald_payments_halt",
                params=("reason",),
                result=("status", "message", "error"),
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
                "emerald_payments_list_payments",
                params=("limit",),
                result=("payments", "error"),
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
                "emerald_payments_list_pending_approvals",
                params=(),
                result=("pending", "error"),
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
                "emerald_payments_send",
                params=(
                    "amount",
                    "confirmation",
                    "currency",
                    "live",
                    "rail",
                    "request_id",
                    "to",
                ),
                result=("error",),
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
        description="Read balances, limits and payments, send a payment after confirmation, and halt payments.",
    ),
    ToolUseContract(
        "emerald-prediction-market-analysis",
        (
            ToolStep(
                "emerald_prediction_markets_evaluate_event_arbitrage",
                params=("params_json",),
                result=("action", "method", "polymarket", "kalshi", "error"),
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
                "emerald_prediction_markets_fetch_kalshi_orderbook",
                params=("params_json",),
                result=("platform", "ticker", "yes_price", "no_price", "error"),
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
                "emerald_prediction_markets_fetch_open_meteo_ensemble",
                params=("params_json",),
                result=(
                    "elevation",
                    "generationtime_ms",
                    "hourly",
                    "hourly_units",
                    "latitude",
                    "longitude",
                    "timezone",
                    "timezone_abbreviation",
                    "error",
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
                "emerald_prediction_markets_fetch_polymarket_orderbook",
                params=("params_json",),
                result=("platform", "event_id", "yes_price", "no_price", "error"),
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
        description="Fetch venue order books and weather ensembles and evaluate event arbitrage.",
    ),
    ToolUseContract(
        "emerald-risk-sizing",
        (
            ToolStep(
                "emerald_risk_bayesian_kelly",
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
                result=(
                    "bayesian_kelly_fraction",
                    "wins",
                    "losses",
                    "cost",
                    "fraction",
                    "max_position_pct",
                    "error",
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
                "emerald_risk_daily_loss_check",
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
                result=("approved", "reason", "risk_score", "halted", "error"),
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
                "emerald_risk_drawdown_check",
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
                result=("approved", "reason", "risk_score", "halted", "error"),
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
                "emerald_risk_empirical_kelly",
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
                result=(
                    "empirical_kelly_fraction",
                    "p",
                    "b",
                    "n_history",
                    "fraction",
                    "max_position_pct",
                    "error",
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
                "emerald_risk_kelly",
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
                result=("max_position_pct", "error"),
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
                "emerald_risk_limits",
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
                result=(
                    "max_position_pct",
                    "max_portfolio_drawdown_pct",
                    "max_daily_loss_pct",
                    "regime_shift_halt",
                    "require_human_approval_live",
                    "error",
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
                "emerald_risk_status",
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
                result=("halted", "equity", "peak_equity", "exchange", "mode", "error"),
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
        description="Check risk status, drawdown and daily loss, read limits and size a stake with Kelly methods.",
    ),
    ToolUseContract(
        "emerald-signal-analysis",
        (
            ToolStep(
                "emerald_signals_alpha",
                params=("asset_class", "signals_json", "ticker"),
                result=("ticker", "action", "note", "error"),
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
                "emerald_signals_distribution_shift",
                params=("asset_class", "signals_json", "ticker"),
                result=("detail", "error"),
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
                "emerald_signals_fuse",
                params=("asset_class", "signals_json", "ticker"),
                result=(
                    "ticker",
                    "action",
                    "posterior_up",
                    "seeded_from_kg",
                    "sources",
                    "prior",
                    "priors",
                    "directions",
                    "error",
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
                "emerald_signals_insider_equilibrium",
                params=("asset_class", "signals_json", "ticker"),
                result=(
                    "ticker",
                    "action",
                    "equilibrium",
                    "schedule",
                    "policy",
                    "inputs",
                    "steps",
                    "error",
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
                "emerald_signals_pattern_classify",
                params=("asset_class", "signals_json", "ticker"),
                result=("detail", "error"),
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
                "emerald_signals_profit_attribution",
                params=("asset_class", "signals_json", "ticker"),
                result=("detail", "error"),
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
                "emerald_signals_regime",
                params=("asset_class", "signals_json", "ticker"),
                result=("ticker", "action", "regimes", "note", "error"),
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
                "emerald_signals_surveillance",
                params=("asset_class", "signals_json", "ticker"),
                result=("ticker", "action", "signal_id", "registered", "error"),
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
        description="Fuse signals and read the regime, alpha, surveillance, patterns and attribution of a ticker.",
    ),
    ToolUseContract(
        "emerald-statarb-analysis",
        (
            ToolStep(
                "emerald_statarb_dynamic_beta",
                params=("params_json",),
                result=("error",),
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
                "emerald_statarb_ou_signal",
                params=("params_json",),
                result=("error",),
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
        description="Read Ornstein-Uhlenbeck signals and dynamic betas for pairs.",
    ),
    ToolUseContract(
        "emerald-strategy-lifecycle",
        (
            ToolStep(
                "emerald_strategy_backtest",
                params=(
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=(
                    "strategy_id",
                    "deflated_sharpe",
                    "hit_rate",
                    "pbo",
                    "priors_written",
                    "error",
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
                "emerald_strategy_export",
                params=(
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=("strategy_id", "format", "note", "error"),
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
                "emerald_strategy_list",
                params=(
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=("strategies", "note", "error"),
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
                "emerald_strategy_promote",
                params=(
                    "format",
                    "n_trials",
                    "name",
                    "prediction_horizon",
                    "returns_json",
                    "strategy_id",
                ),
                result=("strategy_id", "note", "error"),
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
        description="List, backtest, promote and export strategies.",
    ),
    ToolUseContract(
        "emerald-wallet-intelligence",
        (
            ToolStep(
                "emerald_wallet_intel_exit_behavior",
                params=("params_json",),
                result=("error",),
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
                "emerald_wallet_intel_rank_wallets",
                params=("params_json",),
                result=("ok", "error"),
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
                "emerald_wallet_intel_smart_money_convergence",
                params=("params_json",),
                result=("error",),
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
                "emerald_wallet_intel_wallet_profile",
                params=("params_json",),
                result=("error",),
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
        description="Rank wallets and read a wallet profile, exit behaviour and smart-money convergence.",
    ),
    ToolUseContract(
        "emerald-wallet-operation",
        (
            ToolStep(
                "wallet_operation_apply",
                params=("dry_run", "wallet_envelope"),
                result=("error",),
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
        description="Preview or apply one wallet operation envelope.",
    ),
    ToolUseContract(
        "emerald-x402-reference",
        (
            ToolStep(
                "emerald_x402_skill_freshness",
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
                result=("error",),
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
        description="Read the x402 payment preview and the freshness of the agentic-wallet skill, and pay after confirmation.",
    ),
    ToolUseContract(
        "emerald-xrpl-ledger-operations",
        (
            ToolStep(
                "emerald_xrpl_account_info",
                params=("address",),
                result=("error",),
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
                "emerald_xrpl_amm_swap",
                params=(
                    "confirmation",
                    "deliver",
                    "execute",
                    "market",
                    "request_id",
                    "send_max",
                    "wallet_ref",
                ),
                result=("error",),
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
                "emerald_xrpl_balances",
                params=("address",),
                result=("account_data", "lines", "error"),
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
                "emerald_xrpl_book_offers",
                params=("limit", "taker_gets", "taker_pays"),
                result=("error",),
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
                "emerald_xrpl_escrows",
                params=("address",),
                result=("error",),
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
                "emerald_xrpl_halt",
                params=("reason",),
                result=("status", "message", "error"),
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
                "emerald_xrpl_offer_cancel",
                params=(
                    "confirmation",
                    "execute",
                    "offer_sequence",
                    "request_id",
                    "wallet_ref",
                ),
                result=("order_id", "cancelled", "error"),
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
                "emerald_xrpl_offer_create",
                params=(
                    "confirmation",
                    "execute",
                    "market",
                    "request_id",
                    "taker_gets",
                    "taker_pays",
                    "wallet_ref",
                ),
                result=("error",),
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
                "emerald_xrpl_offers",
                params=("address",),
                result=("error",),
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
                "emerald_xrpl_sign",
                params=("confirmation", "preview", "tx", "wallet_ref"),
                result=("error",),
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
                "emerald_xrpl_trust_raise",
                params=(
                    "confirmation",
                    "currency",
                    "execute",
                    "issuer",
                    "limit",
                    "request_id",
                    "wallet_ref",
                ),
                result=("error",),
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
                "emerald_xrpl_trust_remove",
                params=(
                    "confirmation",
                    "currency",
                    "execute",
                    "issuer",
                    "request_id",
                    "wallet_ref",
                ),
                result=("error",),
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
                "emerald_xrpl_trust_set",
                params=(
                    "confirmation",
                    "currency",
                    "execute",
                    "issuer",
                    "limit",
                    "request_id",
                    "wallet_ref",
                ),
                result=("error",),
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
                "emerald_xrpl_wallet_create",
                params=("wallet_ref",),
                result=("error",),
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
        description="Read XRPL accounts, balances, offers, escrows, trust lines and the audit trail, and run wallet, trust, offer and swap operations after confirmation.",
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
        "emerald-bank-risk-checks",
        tools=(
            "emerald_banking_aml_screen",
            "emerald_banking_capital_ratios",
            "emerald_banking_expected_loss",
            "emerald_banking_settlement_chain",
        ),
        prompts=(
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-crypto-analysis",
        tools=(
            "emerald_crypto_arb_scan",
            "emerald_crypto_cointegration",
            "emerald_crypto_funding_rates",
            "emerald_crypto_on_chain",
            "emerald_crypto_whale_alerts",
        ),
        prompts=(
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-trade-debate",
        tools=(
            "emerald_debate_consensus",
            "emerald_debate_history",
            "emerald_debate_record_round",
            "emerald_debate_risk_veto",
            "emerald_debate_start",
            "emerald_debate_submit_argument",
        ),
        prompts=("emerald-exchange-trading-desk",),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        "emerald-derivatives-analysis",
        tools=(
            "emerald_derivatives_calibrate",
            "emerald_derivatives_implied_vol",
            "emerald_derivatives_smile",
            "emerald_derivatives_vol_arb",
        ),
        prompts=(
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-fundamentals-research",
        tools=(
            "emerald_fundamentals_filings",
            "emerald_fundamentals_financials",
            "emerald_fundamentals_forensic_screen",
            "emerald_fundamentals_full_text_search",
            "emerald_fundamentals_mdna",
            "emerald_fundamentals_risk_factors",
            "emerald_fundamentals_standardize",
        ),
        prompts=("emerald-exchange-market-data-analyst",),
        skills=("emerald-exchange-stock-reference",),
    ),
    SurfaceLink(
        "emerald-ingest-snapshot",
        tools=("emerald_ingest_snapshot",),
        prompts=("emerald-exchange-operator",),
        skills=("emerald-exchange-kg-ingestion",),
    ),
    SurfaceLink(
        "emerald-journal-record",
        tools=(
            "emerald_journal_record_geopolitical_risk",
            "emerald_journal_record_sentiment",
            "emerald_journal_record_strategy_card",
        ),
        prompts=("emerald-exchange-operator", "emerald-exchange-portfolio-accountant"),
        skills=("emerald-exchange-performance-records",),
    ),
    SurfaceLink(
        "emerald-market-making-analysis",
        tools=(
            "emerald_market_making_backtest",
            "emerald_market_making_brier",
            "emerald_market_making_fee",
            "emerald_market_making_forensic",
            "emerald_market_making_pbo",
            "emerald_market_making_quote",
            "emerald_market_making_validate",
        ),
        prompts=(
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-guarded-orders",
        tools=(
            "emerald_orders_cancel",
            "emerald_orders_halt",
            "emerald_orders_resume",
            "emerald_orders_status",
            "emerald_orders_submit",
        ),
        prompts=("emerald-exchange-trading-desk", "emerald-exchange-operator"),
        skills=("emerald-exchange-order-execution",),
    ),
    SurfaceLink(
        "emerald-payments",
        tools=(
            "emerald_payments_get_balance",
            "emerald_payments_get_payment",
            "emerald_payments_get_spend_limits",
            "emerald_payments_halt",
            "emerald_payments_list_payments",
            "emerald_payments_list_pending_approvals",
            "emerald_payments_send",
        ),
        prompts=("emerald-exchange-operator", "emerald-exchange-portfolio-accountant"),
        skills=("emerald-exchange-payments",),
    ),
    SurfaceLink(
        "emerald-prediction-market-analysis",
        tools=(
            "emerald_prediction_markets_evaluate_event_arbitrage",
            "emerald_prediction_markets_fetch_kalshi_orderbook",
            "emerald_prediction_markets_fetch_open_meteo_ensemble",
            "emerald_prediction_markets_fetch_polymarket_orderbook",
        ),
        prompts=(
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-prediction-markets",),
    ),
    SurfaceLink(
        "emerald-risk-sizing",
        tools=(
            "emerald_risk_bayesian_kelly",
            "emerald_risk_daily_loss_check",
            "emerald_risk_drawdown_check",
            "emerald_risk_empirical_kelly",
            "emerald_risk_kelly",
            "emerald_risk_limits",
            "emerald_risk_status",
        ),
        prompts=("emerald-exchange-trading-desk", "emerald-exchange-operator"),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        "emerald-signal-analysis",
        tools=(
            "emerald_signals_alpha",
            "emerald_signals_distribution_shift",
            "emerald_signals_fuse",
            "emerald_signals_insider_equilibrium",
            "emerald_signals_pattern_classify",
            "emerald_signals_profit_attribution",
            "emerald_signals_regime",
            "emerald_signals_surveillance",
        ),
        prompts=(
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-statarb-analysis",
        tools=("emerald_statarb_dynamic_beta", "emerald_statarb_ou_signal"),
        prompts=(
            "emerald-exchange-market-data-analyst",
            "emerald-exchange-trading-desk",
        ),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-strategy-lifecycle",
        tools=(
            "emerald_strategy_backtest",
            "emerald_strategy_export",
            "emerald_strategy_list",
            "emerald_strategy_promote",
        ),
        prompts=("emerald-exchange-trading-desk",),
        skills=("emerald-exchange-operations",),
    ),
    SurfaceLink(
        "emerald-wallet-intelligence",
        tools=(
            "emerald_wallet_intel_exit_behavior",
            "emerald_wallet_intel_rank_wallets",
            "emerald_wallet_intel_smart_money_convergence",
            "emerald_wallet_intel_wallet_profile",
        ),
        prompts=("emerald-exchange-market-data-analyst",),
        skills=("emerald-exchange-market-data",),
    ),
    SurfaceLink(
        "emerald-wallet-operation",
        tools=("wallet_operation_apply",),
        prompts=("emerald-exchange-operator",),
        skills=("emerald-exchange-xrpl-agent-wallet",),
    ),
    SurfaceLink(
        "emerald-x402-reference",
        tools=("emerald_x402_skill_freshness",),
        prompts=("emerald-exchange-operator",),
        skills=("emerald-exchange-payments", "x402-agentic-wallet"),
    ),
    SurfaceLink(
        "emerald-xrpl-ledger-operations",
        tools=(
            "emerald_xrpl_account_info",
            "emerald_xrpl_amm_swap",
            "emerald_xrpl_balances",
            "emerald_xrpl_book_offers",
            "emerald_xrpl_escrows",
            "emerald_xrpl_halt",
            "emerald_xrpl_offer_cancel",
            "emerald_xrpl_offer_create",
            "emerald_xrpl_offers",
            "emerald_xrpl_sign",
            "emerald_xrpl_trust_raise",
            "emerald_xrpl_trust_remove",
            "emerald_xrpl_trust_set",
            "emerald_xrpl_wallet_create",
        ),
        prompts=("emerald-exchange-operator", "emerald-exchange-trading-desk"),
        skills=(
            "emerald-exchange-xrpl-payments",
            "emerald-exchange-xrpl-trading",
            "emerald-exchange-xrpl-agent-wallet",
        ),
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


#: What each hand-written tool does: read, write (adds or edits, recoverable) or destructive
#: (overwrites, deletes, sends, runs code or changes access); served as the tool's annotations.
EFFECTS = {
    "emerald_debate_submit_argument": "destructive",
    "emerald_ingest_snapshot": "write",
    "emerald_orders_submit": "destructive",
}
