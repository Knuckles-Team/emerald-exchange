"""Trust line lifecycle: set, raise, get, remove, and both refusals."""

from __future__ import annotations

import json

import pytest

from emerald_exchange.mcp.mcp_xrpl import register_xrpl_tools
from tests.test_quant_bindings import _register
from tests.xrpl_support import ISSUER, Ledger, apply_env, confirm, make_session

pytestmark = [
    pytest.mark.spec("CONN-EMERALD-EXCHANGE-XRPL-R003"),
    pytest.mark.usefixtures("person_confirms"),
]


class _Lines:
    """account_lines replies that follow the applied TrustSet transactions."""

    def __init__(self) -> None:
        self.line: dict | None = None

    def __call__(self, params):
        return {"lines": [] if self.line is None else [self.line]}


def test_trust_line_lifecycle(monkeypatch, tmp_path):
    apply_env(monkeypatch, tmp_path)
    lines = _Lines()
    session, node, _ = make_session(Ledger(account_lines=lines))
    tools = _register(register_xrpl_tools, None, session)
    base = {"issuer": ISSUER, "currency": "USD", "wallet_ref": "known"}

    def run(name, request_id, **extra):
        preview = json.loads(tools[name](request_id=request_id, **base, **extra))
        assert (
            preview["executed"] is False
            and preview["transaction"]["TransactionType"] == "TrustSet"
        )
        done = json.loads(
            tools[name](
                request_id=request_id,
                **base,
                **extra,
                execute=True,
                confirmation=confirm(preview),
            )
        )
        assert done["ledger_result"] == "tesSUCCESS"
        return preview

    first = run("trust_set", "t1", limit="10")
    assert first["transaction"]["LimitAmount"] == {
        "currency": "USD",
        "issuer": ISSUER,
        "value": "10",
    }
    lines.line = {"account": ISSUER, "currency": "USD", "limit": "10", "balance": "0"}

    run("trust_raise", "t2", limit="25")
    lines.line = {**lines.line, "limit": "25"}
    got = json.loads(tools["trust_get"](address="rAddr"))
    assert got["lines"] == [
        {"issuer": ISSUER, "currency": "USD", "limit": "25", "balance": "0"}
    ]

    removed = run("trust_remove", "t3")
    assert removed["transaction"]["LimitAmount"]["value"] == "0"

    # Raising to a limit that is not higher is refused.
    flat = json.loads(tools["trust_raise"](request_id="t4", limit="25", **base))
    assert flat == {"error": "TRUSTLINE_LIMIT_NOT_HIGHER"}
    # Removing a line that still holds a balance is refused.
    lines.line = {**lines.line, "balance": "3"}
    assert json.loads(tools["trust_remove"](request_id="t5", **base)) == {
        "error": "TRUSTLINE_BALANCE_NONZERO"
    }
    assert node.methods().count("submit") == 3
