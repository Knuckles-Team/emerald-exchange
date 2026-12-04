"""wallet_operation_apply composes the SDK proof gate; the venue runs only inside."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from scion_sdk.writeback.wallet_intent import (
    WalletBusinessIntent,
    WalletConfirmation,
    wallet_plan_digest,
)
from scion_sdk.writeback.wallet_proof import WalletProofResult
from scion_sdk.writeback_sinks import governed

from emerald_exchange.mcp.mcp_wallet_operation import (
    ENABLE_FLAG,
    register_wallet_operation_tools,
)
from emerald_exchange.risk_guards import RiskGuard
from tests.test_quant_bindings import _register

pytestmark = pytest.mark.spec("EMERALD-OPS-R014")


class _Venue:
    """A recorded venue: counts every call it receives."""

    name = "paper"
    mode = "paper"

    def __init__(self) -> None:
        self.calls: list[str] = []

    def get_account(self):
        return SimpleNamespace(equity=100000.0, cash=100000.0)

    def get_quote(self, symbol):
        return SimpleNamespace(last=10.0)

    def submit_order(self, *args, **kwargs):
        self.calls.append("submit_order")
        return SimpleNamespace(order_id="PAPER-1")


def _envelope(with_digest: bool = True) -> dict:
    intent = WalletBusinessIntent(
        operation_id="place_order",
        account_id="acct",
        wallet_id="wallet",
        network_id="paper",
        key_id="key",
        params={"symbol": "ABC", "side": "buy", "qty": 1, "order_type": "market"},
    )
    digest = wallet_plan_digest(intent) if with_digest else "0" * 64
    confirmation = WalletConfirmation(
        confirmed_by="owner", confirmed_at_ms=1, plan_digest=digest
    )
    return {
        "intent": intent.model_dump(mode="json"),
        "confirmation": confirmation.model_dump(mode="json"),
    }


class _VerifiedGate:
    async def verify(self, change_set):
        return WalletProofResult(
            outcome="verified",
            reason="verified",
            payload_digest="d" * 64,
            signer_ref="signer",
            trust_revision="1",
        )


@pytest.fixture
def served(monkeypatch, tmp_path):
    monkeypatch.setenv(ENABLE_FLAG, "1")
    monkeypatch.setattr(governed, "ledger_root", lambda: tmp_path)
    venue = _Venue()
    tool = _register(register_wallet_operation_tools, venue, RiskGuard())[
        "wallet_operation_apply"
    ]
    return tool, venue


def test_tool_passes_envelope_and_refuses_without_proof(served, monkeypatch):
    tool, venue = served

    # No proof in the envelope: the real SDK gate refuses; no venue call.
    refused = json.loads(tool(wallet_envelope=_envelope(), dry_run=False))
    assert refused["status"] == "refused" and venue.calls == []

    # A confirmation of a different plan is a scope mismatch, refused by the SDK.
    mismatch = json.loads(tool(wallet_envelope=_envelope(False), dry_run=False))
    assert mismatch["status"] == "refused" and "scope_mismatch" in mismatch["reason"]
    assert venue.calls == []

    # A proof that fails verification: refused, zero venue calls.
    class _Failing:
        async def verify(self, change_set):
            return WalletProofResult(outcome="refused", reason="bad_signature")

    monkeypatch.setattr(governed, "_proof_gate", lambda sink, ctx, ops: _Failing())
    bad = json.loads(tool(wallet_envelope=_envelope(), dry_run=False))
    assert bad["status"] == "refused" and "bad_signature" in bad["reason"]
    assert venue.calls == []

    # A verified proof reaches the venue exactly once.
    monkeypatch.setattr(governed, "_proof_gate", lambda sink, ctx, ops: _VerifiedGate())
    applied = json.loads(tool(wallet_envelope=_envelope(), dry_run=False))
    assert applied["created"] == 1, applied
    assert venue.calls == ["submit_order"]


def test_preview_calls_no_venue(served):
    tool, venue = served
    preview = json.loads(tool(wallet_envelope=_envelope(), dry_run=True))
    assert venue.calls == []
    assert preview["proposals"][0]["symbol"] == "ABC"
