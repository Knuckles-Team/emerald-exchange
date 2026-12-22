"""Preview, confirm and apply one XRPL transaction through governed write-back.

Every mutating operation builds a transaction, runs the spend check, attaches
attribution and previews it. It executes only with a confirmation of the exact
plan: the sink signs and submits inside ``run_writeback`` after the SDK governed
apply, so no ledger effect happens outside it.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from emerald_exchange._cfg import Refusal
from emerald_exchange.effects import person_confirmed
from emerald_exchange.xrpl import attribution, wallet
from emerald_exchange.xrpl.risk import check_spend
from emerald_exchange.xrpl.session import XrplSession

logger = logging.getLogger(__name__)

TARGET = "emerald_xrpl"
ENABLE_FLAG = "EMERALD_ENABLE_XRPL_WRITE"


class XrplApplySink:
    """Signs and submits one confirmed transaction; runs inside ``run_writeback``."""

    domain = TARGET
    enable_flag = ENABLE_FLAG
    risk_tier = "standard"

    def run(self, ctx: Any, ops: dict[str, Any], *, dry_run: bool) -> Any:
        from scion_sdk.writeback_sinks.core import WritebackResult

        result = WritebackResult(target=self.domain)
        tx = ops.get("transaction")
        if not tx:
            result.skipped += 1
            return result
        if dry_run:
            result.proposals.append({"op": tx["TransactionType"], "transaction": tx})
            return result
        session: XrplSession = ctx.backend
        client = session.client()
        signed = wallet.sign(
            tx,
            str(ops["wallet_ref"]),
            store=session.store,
            client=client,
            preview=False,
            confirmation=ops.get("confirmation"),
        )
        submitted = client.request("submit", tx_blob=signed["tx_blob"])
        code = str(submitted.get("engine_result", ""))
        result.proposals.append(
            {
                "engine_result": code,
                "hash": signed["hash"],
                "fee_drops": signed["fee_drops"],
                "sequence": signed["sequence"],
            }
        )
        if code.startswith(("tes", "ter")):
            result.created += 1
        else:
            result.errors += 1
        return result


def register_apply_sink() -> None:
    from scion_sdk.writeback_sinks.core import register_sink

    register_sink(XrplApplySink())


def apply_transaction(
    session: XrplSession,
    tx: Mapping[str, Any],
    wallet_ref: str,
    request_id: str,
    *,
    amount: Any = None,
    currency: str = "XRP",
    execute: bool = False,
    confirmation: Mapping[str, Any] | None = None,
    extra_preview: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Preview ``tx`` or, with a matching confirmation, apply it.

    Raises:
        Refusal: the spend check, kill switch, attribution, wallet and
            confirmation refusals.
    """
    # The plan digest says what is applied; it is not a person's confirmation.
    if execute and not person_confirmed():
        raise Refusal("SIGN_NOT_CONFIRMED")
    client = session.client()
    loaded = wallet.load_wallet(session.store, wallet_ref)
    address = loaded.classic_address
    if amount is None:
        session.governor.guard_effect()
    else:
        check_spend(
            amount,
            currency,
            governor=session.governor,
            client=client,
            address=address,
            request_id=request_id,
            approved=True,
        )
    business = attribution.attach({**tx, "Account": address}, request_id)
    prepared = wallet.prepare(client, business)
    digest = wallet.plan_digest(prepared, client.network, wallet_ref)
    preview = {
        "executed": False,
        "network": client.network,
        "transaction": prepared,
        "fee_drops": prepared["Fee"],
        "sequence": prepared["Sequence"],
        "destination": prepared.get("Destination"),
        "plan_digest": digest,
        **(extra_preview or {}),
    }
    if not execute:
        return preview
    if not wallet._confirmed(confirmation, digest) and not wallet._auto_signed(
        prepared
    ):
        raise Refusal("SIGN_NOT_CONFIRMED")
    manifest = _apply(session, business, wallet_ref, confirmation)
    proposals = manifest.get("proposals") or []
    outcome = proposals[0] if proposals else {}
    code = str(outcome.get("engine_result", ""))
    if manifest.get("status") != "completed" or not code:
        session.governor.record_failure("xrpl")
        raise Refusal(
            "XRPL_APPLY_REFUSED",
            str(manifest.get("reason") or manifest.get("error") or ""),
        )
    (
        session.governor.record_success
        if manifest.get("created")
        else session.governor.record_failure
    )("xrpl")
    return {
        **preview,
        "executed": True,
        "ledger_result": code,
        "hash": outcome.get("hash"),
        "fee_drops": outcome.get("fee_drops"),
    }


def _apply(
    session: XrplSession,
    business: Mapping[str, Any],
    wallet_ref: str,
    confirmation: Mapping[str, Any] | None,
) -> dict[str, Any]:
    from scion_sdk.writeback_sinks.runner import run_writeback

    register_apply_sink()
    return run_writeback(
        TARGET,
        backend=session,
        dry_run=False,
        transaction=dict(business),
        wallet_ref=wallet_ref,
        confirmation=dict(confirmation) if confirmation else None,
    )


def decimal_to_drops(amount: Any) -> int:
    """Whole drops from a decimal XRP string; sub-drop precision is refused."""
    from emerald_exchange.payments.governor import decimal_amount

    drops = decimal_amount(amount) * Decimal(1_000_000)
    if drops != drops.to_integral_value():
        raise Refusal("AMOUNT_INVALID", "XRP has six decimal places")
    return int(drops)
