"""Agent wallet: create, load and sign. No seed or key leaves this module."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any, Protocol

from emerald_exchange._cfg import Refusal, cfg
from emerald_exchange.effects import person_confirmed
from emerald_exchange.xrpl.client import XrplClient

#: Fields the node fills in; they are not part of the business intent.
_AUTOFILL = {"Fee", "Sequence", "LastLedgerSequence", "SigningPubKey", "TxnSignature"}
_LEDGER_WINDOW = 20


class SeedStore(Protocol):
    """Where seeds live: outside the connector, behind the SDK secret facade."""

    def get(self, ref: str) -> str: ...
    def put(self, ref: str, seed: str) -> None: ...


class SdkSeedStore:
    """Reads seeds through the SDK secret facade. Writing needs a vault writer."""

    def get(self, ref: str) -> str:
        from scion_sdk.credentials.runtime_references import (
            RuntimeSecretReferenceError,
            resolve_runtime_secret_reference,
        )

        try:
            return resolve_runtime_secret_reference(ref)
        except (RuntimeSecretReferenceError, ValueError):
            raise Refusal("WALLET_NOT_FOUND") from None

    def put(self, ref: str, seed: str) -> None:
        raise Refusal("WALLET_STORE_UNAVAILABLE")


def _xrpl_wallet(seed: str) -> Any:
    try:
        from xrpl.wallet import Wallet
    except ImportError:
        raise Refusal(
            "PAYMENTS_EXTRA_MISSING", "install emerald-exchange[payments]"
        ) from None
    return Wallet.from_seed(seed)


def create_wallet(store: SeedStore, wallet_ref: str) -> dict[str, str]:
    """Create a wallet, write its seed to the store, return the address only."""
    try:
        from xrpl.wallet import Wallet
    except ImportError:
        raise Refusal(
            "PAYMENTS_EXTRA_MISSING", "install emerald-exchange[payments]"
        ) from None
    wallet = Wallet.create()
    store.put(wallet_ref, wallet.seed)
    return {"wallet_ref": wallet_ref, "address": wallet.classic_address}


def load_wallet(store: SeedStore, wallet_ref: str) -> Any:
    """Resolve a wallet reference to a wallet object. Never serialise the result."""
    seed = store.get(wallet_ref)
    if not seed:
        raise Refusal("WALLET_NOT_FOUND")
    return _xrpl_wallet(seed)


def business_transaction(tx: Mapping[str, Any]) -> dict[str, Any]:
    """The transaction without node-filled fields: the confirmed business intent."""
    return {k: v for k, v in tx.items() if k not in _AUTOFILL}


def intent_for(tx: Mapping[str, Any], network: str, wallet_ref: str) -> Any:
    from scion_sdk.writeback.wallet_intent import WalletBusinessIntent

    business = business_transaction(tx)
    return WalletBusinessIntent(
        operation_id=f"xrpl.{business['TransactionType']}",
        account_id=str(business["Account"]),
        wallet_id=str(business["Account"]),
        network_id=network,
        key_id=wallet_ref,
        params=json.loads(json.dumps(business)),
    )


def plan_digest(tx: Mapping[str, Any], network: str, wallet_ref: str) -> str:
    from scion_sdk.writeback.wallet_intent import wallet_plan_digest

    return wallet_plan_digest(intent_for(tx, network, wallet_ref))


def prepare(client: XrplClient, tx: Mapping[str, Any]) -> dict[str, Any]:
    """Fill fee, sequence and last-ledger from the node."""
    fee = client.request("fee")
    info = client.request("account_info", account=tx["Account"], ledger_index="current")
    return {
        **tx,
        "Fee": str(fee["drops"]["open_ledger_fee"]),
        "Sequence": int(info["account_data"]["Sequence"]),
        "LastLedgerSequence": int(fee["ledger_current_index"]) + _LEDGER_WINDOW,
    }


def _auto_signed(tx: Mapping[str, Any]) -> bool:
    """Whether ``tx`` matches an entry of ``xrpl.auto_sign`` (Fixed, default empty)."""
    entries = cfg("xrpl.auto_sign", [], cast=json.loads)
    business = business_transaction(tx)
    amount = business.get("Amount")
    value = amount.get("value") if isinstance(amount, dict) else amount
    for entry in entries if isinstance(entries, list) else []:
        if (
            isinstance(entry, dict)
            and entry.get("operation") == f"xrpl.{business['TransactionType']}"
            and str(entry.get("amount")) == str(value)
            and entry.get("destination") == business.get("Destination")
        ):
            return True
    return False


def sign(
    tx: Mapping[str, Any],
    wallet_ref: str,
    *,
    store: SeedStore,
    client: XrplClient,
    preview: bool = True,
    confirmation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Preview or sign ``tx``.

    ``preview=True`` returns the decoded transaction, the fee and the account
    sequence, and no signature. A real signature needs a confirmation of the
    exact plan (or a matching ``xrpl.auto_sign`` entry).

    Raises:
        Refusal: ``WALLET_NOT_FOUND``, ``SIGN_NOT_CONFIRMED``.
    """
    wallet = load_wallet(store, wallet_ref)
    unsigned = {**tx, "Account": wallet.classic_address}
    prepared = prepare(client, unsigned)
    digest = plan_digest(prepared, client.network, wallet_ref)
    if preview:
        return {
            "signed": False,
            "transaction": prepared,
            "fee_drops": prepared["Fee"],
            "sequence": prepared["Sequence"],
            "plan_digest": digest,
        }
    if not person_confirmed() or not (
        _confirmed(confirmation, digest) or _auto_signed(prepared)
    ):
        raise Refusal("SIGN_NOT_CONFIRMED")
    from xrpl.core import binarycodec
    from xrpl.models.transactions.transaction import Transaction
    from xrpl.transaction import sign as xrpl_sign

    signed = xrpl_sign(Transaction.from_xrpl(prepared), wallet)
    return {
        "signed": True,
        "tx_blob": binarycodec.encode(signed.to_xrpl()),
        "hash": signed.get_hash(),
        "fee_drops": prepared["Fee"],
        "sequence": prepared["Sequence"],
        "plan_digest": digest,
    }


def _confirmed(confirmation: Mapping[str, Any] | None, digest: str) -> bool:
    if not confirmation:
        return False
    from pydantic import ValidationError
    from scion_sdk.writeback.wallet_intent import WalletConfirmation

    try:
        parsed = WalletConfirmation.model_validate(dict(confirmation))
    except ValidationError:
        return False
    return parsed.plan_digest == digest
