"""What Emerald Exchange provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence="Check accounts, positions, orders, quotes and price history across paper, Alpaca and crypto exchanges, and browse prediction markets.",
    asks=(
        "What is my buying power and which positions am I holding right now?",
        "Give me the latest quote for AAPL and its daily bars for the last month.",
        "Search the prediction markets on a venue for events about interest rates.",
    ),
    example=ProfileExample(
        tool="emerald_exchange_get_account",
        arguments={},
        text="Returns the balances and buying power of the active backend, which is the paper backend by default; nothing is traded.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Account and positions",
            can_do="Read balances, open positions, account snapshots and valuations, and see which exchange backends are available.",
            tools=(
                "emerald_exchange_exchanges",
                "emerald_exchange_get_account",
                "emerald_exchange_get_account_positions",
                "emerald_exchange_get_account_snapshot",
                "emerald_exchange_get_account_valuation",
                "emerald_exchange_get_positions",
            ),
        ),
        ProfilePurpose(
            purpose="Orders",
            can_do="List and search orders, and read one order or its status.",
            tools=(
                "emerald_exchange_list_orders",
                "emerald_exchange_search_orders",
                "emerald_exchange_get_order",
                "emerald_exchange_get_order_status",
            ),
        ),
        ProfilePurpose(
            purpose="Quotes and price history",
            can_do="Read quotes, historical bars, dividends, news and benchmark index levels for a symbol.",
            tools=(
                "emerald_exchange_get_quote",
                "emerald_exchange_get_stock_quote",
                "emerald_exchange_get_historical",
                "emerald_exchange_get_stock_bars",
                "emerald_exchange_get_stock_dividends",
                "emerald_exchange_get_stock_news",
                "emerald_exchange_get_exchange_history",
                "emerald_exchange_get_benchmark_levels",
            ),
        ),
        ProfilePurpose(
            purpose="Prediction markets",
            can_do="List, search and read prediction-market events and markets on a venue.",
            tools=(
                "emerald_exchange_list_events",
                "emerald_exchange_get_event",
                "emerald_exchange_search_events",
                "emerald_exchange_list_markets",
                "emerald_exchange_get_market",
                "emerald_exchange_search_markets",
            ),
        ),
        ProfilePurpose(
            purpose="Company and activity records",
            can_do="Read company datasets, multi-asset provider records and validated statement rows.",
            tools=(
                "emerald_exchange_get_company_records",
                "emerald_exchange_get_multi_asset_records",
                "emerald_exchange_get_csv_activities",
            ),
        ),
    ),
    settings=(
        ProfileSetting(
            name="FMP_API_KEY",
            required=False,
            meaning="API key for company datasets.",
            example="your-fmp-api-key",
        ),
        ProfileSetting(
            name="TWELVE_DATA_API_KEY",
            required=False,
            meaning="API key for the Twelve Data price provider.",
            example="your-twelve-data-key",
        ),
        ProfileSetting(
            name="DATABENTO_API_KEY",
            required=False,
            meaning="API key for Databento market data.",
            example="your-databento-key",
        ),
        ProfileSetting(
            name="EDGAR_IDENTITY",
            required=False,
            meaning="Name and email sent to SEC EDGAR when it is queried.",
            example="Your Name you@example.com",
        ),
    ),
)

DECLARATION = ConnectorDeclaration(
    profile=PROFILE,
    title="Emerald Exchange",
    capabilities=(
        CapabilityClaim(
            id="venue.account.binding", tool="emerald_exchange_get_account_snapshot"
        ),
        CapabilityClaim(id="venue.orders.submit", tool="emerald_orders_submit"),
        CapabilityClaim(id="venue.orders.cancel", tool="emerald_orders_cancel"),
        CapabilityClaim(id="venue.portfolio", tool="emerald_exchange_get_positions"),
        CapabilityClaim(id="venue.market_data", tool="emerald_exchange_get_quote"),
        CapabilityClaim(
            id="venue.orders.list",
            tool="emerald_exchange_list_orders",
            ignore=("account", "position", "snapshot"),
        ),
        CapabilityClaim(
            id="venue.orders.search",
            tool="emerald_exchange_search_orders",
            ignore=("account", "position", "snapshot"),
        ),
        CapabilityClaim(
            id="venue.orders.get",
            tool="emerald_exchange_get_order",
            arguments={"resource_id": "order_id"},
            ignore=("account", "snapshot", "position"),
        ),
        CapabilityClaim(
            id="venue.guide", uri="skill://emerald-exchange-leveraged-trading/SKILL.md"
        ),
        CapabilityClaim(id="finance", tool="emerald_exchange_get_positions"),
    ),
)
