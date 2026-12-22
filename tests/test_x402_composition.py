"""x402 signs through the XRPL wallet path and imports no XRPL library module."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from emerald_exchange.mcp.mcp_x402 import register_x402_tools
from emerald_exchange.xrpl import wallet
from tests.test_quant_bindings import _register
from tests.xrpl_support import (
    ISSUER,
    RLUSD,
    Http,
    Ledger,
    apply_env,
    confirm,
    make_session,
)

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R005"),
    pytest.mark.usefixtures("person_confirms"),
]

ROOT = Path(__file__).resolve().parents[1] / "emerald_exchange" / "x402"


def test_wallet_signing_reuses_xrpl(monkeypatch, tmp_path):
    imported: set[str] = set()
    for path in ROOT.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                imported.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
    assert not [m for m in imported if m == "xrpl" or m.startswith("xrpl.")]
    assert "emerald_exchange.xrpl.wallet" in imported

    apply_env(monkeypatch, tmp_path)
    monkeypatch.setenv("XRPL_RLUSD_ISSUER_TESTNET", ISSUER)
    signed: list[str] = []
    real = wallet.sign
    monkeypatch.setattr(
        wallet, "sign", lambda *a, **k: (signed.append("x"), real(*a, **k))[1]
    )
    lines = {
        "lines": [{"account": ISSUER, "currency": RLUSD, "limit": "9", "balance": "0"}]
    }
    session, node, _ = make_session(Ledger(account_lines=lines))
    tool = _register(register_x402_tools, None, session, Http())["emerald_x402"]
    args = {
        "resource": "https://api.example/data",
        "max_amount": "5",
        "wallet_ref": "known",
    }
    plan = json.loads(tool(action="pay", **args))
    assert json.loads(
        tool(
            action="pay", **args, execute=True, confirmation=confirm(plan["settlement"])
        )
    )["paid"]
    assert signed  # the payment was signed by emerald_exchange.xrpl.wallet.sign
