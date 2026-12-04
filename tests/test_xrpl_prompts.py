"""The XRPL prompts are listed and name only registered tools."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from tests.xrpl_support import served

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R011")

PROMPTS = Path(__file__).resolve().parents[1] / "emerald_exchange" / "prompts"
NAMES = ("xrpl_payment", "xrpl_escrow_work", "xrpl_spending_limit_check")


def test_packaged_prompts_list():
    tools, prompts, _ = served()
    for name in NAMES:
        assert name in prompts
        text = json.loads((PROMPTS / f"{name}.json").read_text())["instructions"][
            "core_directive"
        ]
        named = set(re.findall(r"emerald_xrpl_[a-z_0-9]+", text))
        assert named and named <= tools, named - tools
        assert not re.search(r"\b\d+(\.\d+)?\s*(XRP|RLUSD)\b", text)  # no limit value
