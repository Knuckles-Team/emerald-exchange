"""The base install imports without payment libraries; live rails name the extra."""

from __future__ import annotations

import subprocess
import sys
import textwrap
import tomllib
from pathlib import Path

import pytest

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-X402-R012")

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = textwrap.dedent(
    """
    import importlib.abc, sys

    BLOCKED = ("xrpl", "eth_account", "web3", "coinbase", "cdp")

    class Block(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            if name.split(".")[0] in BLOCKED:
                raise ImportError(f"blocked {name}")

    sys.meta_path.insert(0, Block())
    import emerald_exchange.mcp_server  # noqa: F401
    from emerald_exchange.mcp.mcp_payments import default_service
    from emerald_exchange.risk_guards import RiskGuard
    from emerald_exchange._cfg import Refusal

    service = default_service(RiskGuard())
    for rail in ("ledger", "stablecoin"):
        try:
            service.send(rail, "d", "1", "USD", "r", live=True)
        except Refusal as exc:
            assert exc.code == "PAYMENTS_EXTRA_MISSING", exc.code
            assert "payments" in exc.detail
        else:
            raise SystemExit("expected a refusal")
    assert not [m for m in sys.modules if m.split(".")[0] in BLOCKED]
    print("ok")
    """
)


def test_base_install_imports_without_payment_libraries():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert not [
        d
        for d in project["dependencies"]
        if d.lower().startswith(("xrpl", "eth", "web3"))
    ]
    extras = project["optional-dependencies"]
    assert "payments" in extras and any(
        "payments" in e or "xrpl" in e for e in extras["all"] + extras["payments"]
    )
    done = subprocess.run(
        [sys.executable, "-I", "-c", SCRIPT],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT), "PATH": "/usr/bin"},
        timeout=120,
    )
    assert done.returncode == 0 and done.stdout.strip().endswith("ok"), done.stderr[
        -800:
    ]
