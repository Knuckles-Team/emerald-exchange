"""Agent attribution: a SourceTag and one memo on every mutating transaction."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.xrpl.client import XrplClient

MEMO_TYPE = "agent-attribution"
MAX_MEMO_BYTES = 256


def _hex(text: str) -> str:
    return text.encode("utf-8").hex().upper()


def _unhex(value: str) -> str:
    try:
        return bytes.fromhex(value).decode("utf-8")
    except ValueError:
        return ""


def require_configured() -> None:
    """Refuse with ``ATTRIBUTION_MISSING`` unless the tag and agent id are set."""
    tag = cfg("xrpl.source_tag", "")
    if tag in ("", None) or not str(cfg("xrpl.agent_id", "") or ""):
        raise Refusal("ATTRIBUTION_MISSING")


def attach(tx: dict[str, Any], request_id: str) -> dict[str, Any]:
    """Return ``tx`` with the SourceTag and the attribution memo set.

    Raises:
        Refusal: ``ATTRIBUTION_MISSING`` when ``xrpl.source_tag`` or
            ``xrpl.agent_id`` is unset; ``MEMO_TOO_LARGE`` over 256 bytes.
    """
    tag = cfg("xrpl.source_tag", "")
    agent = str(cfg("xrpl.agent_id", "") or "")
    if tag in ("", None) or not agent or not request_id:
        raise Refusal("ATTRIBUTION_MISSING")
    try:
        source_tag = int(tag)
    except (TypeError, ValueError):
        raise Refusal("ATTRIBUTION_MISSING") from None
    data = f"{agent}|{request_id}"
    if len(data.encode("utf-8")) > MAX_MEMO_BYTES:
        raise Refusal("MEMO_TOO_LARGE")
    memos = [m for m in tx.get("Memos", []) if _memo_type(m) != MEMO_TYPE]
    memos.append({"Memo": {"MemoType": _hex(MEMO_TYPE), "MemoData": _hex(data)}})
    return {**tx, "SourceTag": source_tag, "Memos": memos}


def _memo_type(memo: dict[str, Any]) -> str:
    return _unhex(str(memo.get("Memo", {}).get("MemoType", "")))


def audit_trail(
    client: XrplClient, address: str, limit: int = 400
) -> list[dict[str, Any]]:
    """Attributed transactions of ``address`` read from ``account_tx``."""
    result = client.request(
        "account_tx",
        account=address,
        ledger_index_min=-1,
        ledger_index_max=-1,
        limit=limit,
    )
    entries: list[dict[str, Any]] = []
    for item in result.get("transactions", []):
        tx = item.get("tx_json") or item.get("tx") or {}
        for memo in tx.get("Memos", []):
            if _memo_type(memo) != MEMO_TYPE:
                continue
            agent, _, request = _unhex(
                str(memo.get("Memo", {}).get("MemoData", ""))
            ).partition("|")
            entries.append(
                {
                    "hash": tx.get("hash") or item.get("hash", ""),
                    "tag": tx.get("SourceTag"),
                    "agent": agent,
                    "request": request,
                    "ledger_index": item.get("ledger_index") or tx.get("ledger_index"),
                    "type": tx.get("TransactionType"),
                    "amount": tx.get("Amount"),
                    "date": tx.get("date"),
                }
            )
    return entries


#: Ripple epoch: seconds from 1970-01-01 to 2000-01-01.
RIPPLE_EPOCH = 946684800


def within_24h(entry: dict[str, Any], now: datetime | None = None) -> bool:
    """Whether a trail entry's ledger date is within the trailing 24 hours."""
    date = entry.get("date")
    if date is None:
        return False
    moment = datetime.fromtimestamp(int(date) + RIPPLE_EPOCH, UTC)
    return (now or datetime.now(UTC)) - moment <= timedelta(hours=24)
