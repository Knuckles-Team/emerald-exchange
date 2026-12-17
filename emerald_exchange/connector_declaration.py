"""What Emerald Exchange provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
)

DECLARATION = ConnectorDeclaration(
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
            id="venue.markets.list",
            tool="emerald_exchange_list_markets",
            arguments={"position": "cursor"},
            ignore=("account", "snapshot"),
        ),
        CapabilityClaim(
            id="venue.markets.search",
            tool="emerald_exchange_search_markets",
            ignore=("account", "position", "snapshot"),
        ),
        CapabilityClaim(
            id="venue.markets.get",
            tool="emerald_exchange_get_market",
            arguments={"resource_id": "market_id"},
            ignore=("account", "position", "snapshot", "limit"),
        ),
        CapabilityClaim(
            id="venue.events.list",
            tool="emerald_exchange_list_events",
            arguments={"position": "cursor"},
            ignore=("account", "snapshot"),
        ),
        CapabilityClaim(
            id="venue.events.search",
            tool="emerald_exchange_search_events",
            ignore=("account", "position", "snapshot"),
        ),
        CapabilityClaim(
            id="venue.events.get",
            tool="emerald_exchange_get_event",
            arguments={"resource_id": "event_id"},
            ignore=("account", "position", "snapshot", "limit"),
        ),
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
            id="venue.ledger.list",
            tool="emerald_payments_list_payments",
            ignore=("account", "position", "snapshot", "query"),
        ),
        CapabilityClaim(
            id="venue.guide", uri="skill://emerald-exchange-leveraged-trading/SKILL.md"
        ),
        CapabilityClaim(id="finance", tool="emerald_exchange_get_positions"),
    ),
)
