"""SourceTag, memo and audit-trail read-back."""

from __future__ import annotations

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.xrpl import attribution
from emerald_exchange.xrpl.client import XrplClient
from tests.xrpl_support import DESTINATION, ENV, Ledger

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R007")


def _hex(text: str) -> str:
    return text.encode().hex().upper()


def test_source_tag_memo_audit_trail(monkeypatch):
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    tx = attribution.attach(
        {"TransactionType": "Payment", "Destination": DESTINATION}, "req-9"
    )
    assert tx["SourceTag"] == 7777
    memo = tx["Memos"][0]["Memo"]
    assert memo == {
        "MemoType": _hex("agent-attribution"),
        "MemoData": _hex("agent-1|req-9"),
    }

    recorded = {
        "transactions": [
            {
                "ledger_index": 55,
                "tx_json": {
                    "hash": "ABC",
                    "TransactionType": "Payment",
                    "SourceTag": 7777,
                    "Amount": "1000000",
                    "date": 1,
                    "Memos": tx["Memos"],
                },
            },
            {
                "ledger_index": 56,
                "tx_json": {"hash": "NOTAG", "TransactionType": "Payment"},
            },
        ]
    }
    client = XrplClient("testnet", "http://x", Ledger(account_tx=recorded))
    trail = attribution.audit_trail(client, "rAddr")
    assert trail == [
        {
            "hash": "ABC",
            "tag": 7777,
            "agent": "agent-1",
            "request": "req-9",
            "ledger_index": 55,
            "type": "Payment",
            "amount": "1000000",
            "date": 1,
        }
    ]


def test_missing_configuration_and_oversized_memo_are_refused(monkeypatch):
    monkeypatch.delenv("XRPL_SOURCE_TAG", raising=False)
    monkeypatch.delenv("XRPL_AGENT_ID", raising=False)
    with pytest.raises(Refusal) as missing:
        attribution.attach({}, "r")
    assert missing.value.code == "ATTRIBUTION_MISSING"
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    with pytest.raises(Refusal) as large:
        attribution.attach({}, "x" * 300)
    assert large.value.code == "MEMO_TOO_LARGE"
