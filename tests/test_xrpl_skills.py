"""The three XRPL skills resolve and name only registered tools."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.xrpl_support import served

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R012")

SKILLS = Path(__file__).resolve().parents[1] / "emerald_exchange" / "skills"
NAMES = (
    "emerald-exchange-xrpl-agent-wallet",
    "emerald-exchange-xrpl-payments",
    "emerald-exchange-xrpl-trading",
)


def test_xrpl_skill_packages():
    tools, _, resources = served()
    for name in NAMES:
        assert any(u.startswith(f"skill://{name}") for u in resources), name
        text = (SKILLS / name / "SKILL.md").read_text()
        named = set(re.findall(r"`(emerald_xrpl_[a-z_0-9]+)`", text))
        assert named and named <= tools, named - tools
        assert "plan_digest" in text and "confirmation" in text
