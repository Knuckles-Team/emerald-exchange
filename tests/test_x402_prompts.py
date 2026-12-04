"""The x402 prompts are listed and name only registered tools."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from tests.xrpl_support import served

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R007")

PROMPTS = Path(__file__).resolve().parents[1] / "emerald_exchange" / "prompts"
NAMES = ("x402_purchase", "x402_spending_limit_check")


def test_x402_prompts_list():
    tools, prompts, _ = served()
    for name in NAMES:
        assert name in prompts
        text = json.loads((PROMPTS / f"{name}.json").read_text())["instructions"][
            "core_directive"
        ]
        named = set(re.findall(r"emerald_(?:x402|xrpl)_[a-z_0-9]+", text))
        assert named and named <= tools, named - tools
        assert not re.search(r"\b\d+(\.\d+)?\s*(XRP|RLUSD)\b", text)
