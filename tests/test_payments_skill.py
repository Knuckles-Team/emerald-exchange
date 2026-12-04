"""The payments skill resolves and names only registered tools."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.xrpl_support import served

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R014")

SKILL = (
    Path(__file__).resolve().parents[1]
    / "emerald_exchange"
    / "skills"
    / "emerald-exchange-payments"
    / "SKILL.md"
)


def test_payments_skill_lists_and_names_real_tools():
    tools, _, resources = served()
    assert any(u.startswith("skill://emerald-exchange-payments") for u in resources)
    text = SKILL.read_text()
    named = set(re.findall(r"`(emerald_payments_[a-z_0-9]+)`", text))
    assert len(named) == 7 and named <= tools, named - tools
    assert "paper" in text.lower() and "halt" in text and "approval" in text
    assert not re.search(r"\b\d+(\.\d+)?\s*(XRP|RLUSD|USDC)\b", text)  # no limit value
    assert "skill://x402-agentic-wallet" in text  # referenced, not copied
