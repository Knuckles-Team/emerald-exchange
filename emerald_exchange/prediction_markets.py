"""Read-only prediction-market records for the arbora finance read port.

``PredictionMarketReader`` lists, searches and fetches markets and events from
the two public venue APIs and returns the provider records with ``source``,
``as_of``, ``session``, ``currency``, ``unit`` and ``provenance``. It computes
nothing and fabricates nothing: a venue failure raises
:class:`ProviderUnavailable`, which carries no provider message. No order call
exists in this module.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

logger = logging.getLogger(__name__)

KALSHI_API = "https://api.elections.kalshi.com/trade-api/v2"
POLYMARKET_API = "https://gamma-api.polymarket.com"
VENUES = ("kalshi", "polymarket")

#: ``fetch(url, params) -> decoded JSON``; the default is a bounded httpx GET.
Fetch = Callable[[str, dict[str, Any]], Any]


class ProviderUnavailable(RuntimeError):
    """The venue could not answer. The message never carries provider text."""

    def __init__(self) -> None:
        super().__init__("provider_unavailable")


def _http_fetch(url: str, params: dict[str, Any]) -> Any:
    import httpx

    response = httpx.get(url, params=params, timeout=15.0)
    response.raise_for_status()
    return response.json()


def _text(record: dict[str, Any], *keys: str) -> str:
    return " ".join(str(record.get(key) or "") for key in keys).lower()


class PredictionMarketReader:
    """Markets and events from Kalshi and Polymarket, read only."""

    def __init__(self, fetch: Fetch | None = None) -> None:
        self._fetch = fetch or _http_fetch

    # -- envelope -------------------------------------------------------

    @staticmethod
    def _envelope(
        venue: str, records: list[dict[str, Any]], url: str
    ) -> dict[str, Any]:
        kalshi = venue == "kalshi"
        for record in records:
            record["venue"] = venue
        return {
            "records": records,
            "source": venue,
            "as_of": datetime.now(UTC).isoformat(),
            "session": "continuous",
            "currency": "USD" if kalshi else "USDC",
            "unit": "cents" if kalshi else "probability",
            "provenance": {"venue": venue, "endpoint": url, "mode": "read_only"},
        }

    def _get(self, url: str, params: dict[str, Any]) -> Any:
        try:
            return self._fetch(url, params)
        except Exception as exc:  # the provider message is never returned
            logger.error("Operation failed: error_type=%s", type(exc).__name__)
            raise ProviderUnavailable from None

    @staticmethod
    def _venue(venue: str) -> str:
        if venue not in VENUES:
            raise ValueError(f"venue must be one of {VENUES}")
        return venue

    # -- markets --------------------------------------------------------

    def list_markets(
        self,
        venue: str,
        status: str = "",
        limit: int = 100,
        cursor: str = "",
        event_id: str = "",
    ) -> dict[str, Any]:
        venue = self._venue(venue)
        if venue == "kalshi":
            url = f"{KALSHI_API}/markets"
            params: dict[str, Any] = {"limit": limit}
            if status:
                params["status"] = status
            if cursor:
                params["cursor"] = cursor
            if event_id:
                params["event_ticker"] = event_id
            body = self._get(url, params)
            out = self._envelope(venue, list(body.get("markets", [])), url)
            out["next_cursor"] = body.get("cursor") or ""
            return out
        url = f"{POLYMARKET_API}/markets"
        params = {"limit": limit, "offset": int(cursor or 0)}
        if status:
            params["closed"] = str(status == "closed").lower()
        if event_id:
            params["event_id"] = event_id
        records = list(self._get(url, params))
        out = self._envelope(venue, records, url)
        out["next_cursor"] = str(int(cursor or 0) + len(records)) if records else ""
        return out

    def search_markets(
        self, venue: str, query: str, status: str = "", limit: int = 100
    ) -> dict[str, Any]:
        page = self.list_markets(venue, status=status, limit=limit)
        needle = query.lower()
        page["records"] = [
            r
            for r in page["records"]
            if needle in _text(r, "title", "subtitle", "question", "ticker", "slug")
        ]
        return page

    def get_market(self, venue: str, market_id: str) -> dict[str, Any]:
        venue = self._venue(venue)
        if venue == "kalshi":
            url = f"{KALSHI_API}/markets/{market_id}"
            record = self._get(url, {}).get("market", {})
        else:
            url = f"{POLYMARKET_API}/markets/{market_id}"
            record = self._get(url, {})
        if not record:
            raise ProviderUnavailable
        return self._envelope(venue, [record], url)

    # -- events ---------------------------------------------------------

    def list_events(
        self,
        venue: str,
        status: str = "",
        limit: int = 100,
        cursor: str = "",
    ) -> dict[str, Any]:
        venue = self._venue(venue)
        if venue == "kalshi":
            url = f"{KALSHI_API}/events"
            params: dict[str, Any] = {"limit": limit}
            if status:
                params["status"] = status
            if cursor:
                params["cursor"] = cursor
            body = self._get(url, params)
            out = self._envelope(venue, list(body.get("events", [])), url)
            out["next_cursor"] = body.get("cursor") or ""
            return out
        url = f"{POLYMARKET_API}/events"
        params = {"limit": limit, "offset": int(cursor or 0)}
        if status:
            params["closed"] = str(status == "closed").lower()
        records = list(self._get(url, params))
        out = self._envelope(venue, records, url)
        out["next_cursor"] = str(int(cursor or 0) + len(records)) if records else ""
        return out

    def search_events(
        self, venue: str, query: str, status: str = "", limit: int = 100
    ) -> dict[str, Any]:
        page = self.list_events(venue, status=status, limit=limit)
        needle = query.lower()
        page["records"] = [
            r
            for r in page["records"]
            if needle
            in _text(r, "title", "sub_title", "slug", "event_ticker", "ticker")
        ]
        return page

    def get_event(self, venue: str, event_id: str) -> dict[str, Any]:
        venue = self._venue(venue)
        if venue == "kalshi":
            url = f"{KALSHI_API}/events/{event_id}"
            body = self._get(url, {})
            record = {**body.get("event", {}), "markets": body.get("markets", [])}
            found = bool(body.get("event"))
        else:
            url = f"{POLYMARKET_API}/events/{event_id}"
            record = self._get(url, {})
            found = bool(record)
        if not found:
            raise ProviderUnavailable
        return self._envelope(venue, [record], url)
