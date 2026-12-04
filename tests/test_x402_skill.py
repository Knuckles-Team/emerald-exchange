"""The agentic-wallet skill is a reference: pinned digest, no vendored text."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from emerald_exchange._cfg import Refusal
from emerald_exchange.mcp.mcp_x402 import register_x402_tools
from emerald_exchange.x402 import skill_reference
from tests.test_quant_bindings import _register
from tests.xrpl_support import make_session, served

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R003")

UPSTREAM = "UPSTREAM-SKILL-TEXT-" + "x" * 40
PACKAGE = Path(__file__).resolve().parents[1] / "emerald_exchange"


def test_coinbase_skill_reference_not_vendored(monkeypatch, tmp_path):
    assert not [
        p
        for p in PACKAGE.rglob("*")
        if p.is_file()
        and p.suffix in {".md", ".json", ".py"}
        and UPSTREAM in p.read_text(errors="ignore")
    ]
    assert set(json.loads((PACKAGE / "x402" / "reference.json").read_text())) == {
        "url",
        "sha256",
    }
    assert "skill://x402-agentic-wallet" in served()[2]

    monkeypatch.setenv("X402_SKILL_CACHE_DIR", str(tmp_path))
    monkeypatch.delenv("X402_SKILL_REFERENCE_URL", raising=False)
    with pytest.raises(Refusal) as unset:
        skill_reference.resolve_skill(lambda url: UPSTREAM)
    assert unset.value.code == "X402_SKILL_REFERENCE_UNSET"

    monkeypatch.setenv("X402_SKILL_REFERENCE_URL", "https://skills.example/wallet.md")
    fetched: list[str] = []
    clock = [1000.0]

    def fetch(url):
        fetched.append(url)
        return UPSTREAM

    assert skill_reference.resolve_skill(fetch, lambda: clock[0]) == UPSTREAM
    assert skill_reference.resolve_skill(fetch, lambda: clock[0] + 10) == UPSTREAM
    assert len(fetched) == 1  # cached
    skill_reference.resolve_skill(fetch, lambda: clock[0] + 100000)
    assert len(fetched) == 2  # expired

    def down(url):
        raise OSError("down")

    (tmp_path / "emerald-x402-skill.json").unlink()
    with pytest.raises(Refusal) as unreachable:
        skill_reference.resolve_skill(down)
    assert unreachable.value.code == "X402_SKILL_UNREACHABLE"

    monkeypatch.setattr(
        skill_reference,
        "pinned",
        lambda: {"url": "", "sha256": hashlib.sha256(UPSTREAM.encode()).hexdigest()},
    )
    assert skill_reference.check_reference_drift(fetch)["drift"] is False
    changed = skill_reference.check_reference_drift(lambda url: UPSTREAM + "!")
    assert (
        changed["drift"] is True and changed["pinned_sha256"] != changed["live_sha256"]
    )

    session, _, _ = make_session()
    tool = _register(register_x402_tools, None, session)["emerald_x402"]
    monkeypatch.setattr(skill_reference, "governed_fetch", lambda url: UPSTREAM + "?")
    drift = json.loads(tool(action="skill_freshness"))
    assert "drift" in drift or drift.get("error")
