"""XRP Ledger tools: one typed tool per operation. CONCEPT:EX-AHE.harness.ee-8.

Reads return the ledger's result unchanged. Every mutating tool previews first
(``execute=False``) and executes only with a ``confirmation`` of the exact plan
digest the preview returned, through the governed write-back path. Testnet is
the default network; mainnet needs a production opt-in row.
"""

from __future__ import annotations

from typing import Any

from emerald_exchange.mcp._refusals import json_tool
from emerald_exchange.xrpl import (
    account,
    attribution,
    dex,
    escrow,
    payments,
    risk,
    trust_lines,
    wallet,
)
from emerald_exchange.xrpl.session import XrplSession, default_session

_READ = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}
_WRITE = {"readOnlyHint": False, "destructiveHint": True, "openWorldHint": True}
_HALT = {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}


def register_xrpl_tools(
    mcp: Any, risk_guard: Any = None, session: XrplSession | None = None
) -> None:
    """Register the ``emerald_xrpl_*`` tools."""
    from emerald_exchange.risk_guards import RiskGuard

    state = session or default_session(risk_guard or RiskGuard())

    def tool(name: str, annotations: dict[str, Any]) -> Any:
        return mcp.tool(
            name=f"emerald_xrpl_{name}", tags={"xrpl"}, annotations=annotations
        )

    # -- wallet ---------------------------------------------------------------

    @tool("wallet_create", _WRITE)
    @json_tool
    def wallet_create(wallet_ref: str) -> dict[str, Any]:
        """Create an agent wallet; the seed goes to the secret store and only the address returns."""
        return wallet.create_wallet(state.store, wallet_ref)

    @tool("wallet_load", _READ)
    @json_tool
    def wallet_load(wallet_ref: str) -> dict[str, Any]:
        """Resolve a wallet reference to its address. No seed or key is returned."""
        loaded = wallet.load_wallet(state.store, wallet_ref)
        return {"wallet_ref": wallet_ref, "address": loaded.classic_address}

    @tool("sign", _WRITE)
    @json_tool
    def sign(
        tx: dict[str, Any],
        wallet_ref: str,
        preview: bool = True,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Preview (default) or sign a transaction. A signature needs a confirmation of the plan digest."""
        out = wallet.sign(
            tx,
            wallet_ref,
            store=state.store,
            client=state.client(),
            preview=preview,
            confirmation=confirmation,
        )
        out.pop("tx_blob", None)
        return out

    # -- payments -------------------------------------------------------------

    @tool("send_xrp", _WRITE)
    @json_tool
    def send_xrp(
        destination: str,
        amount: str,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Preview or send XRP (decimal string). Executes only with a confirmation of the preview's plan_digest."""
        return payments.send_xrp(
            state,
            destination,
            amount,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("send_rlusd", _WRITE)
    @json_tool
    def send_rlusd(
        destination: str,
        amount: str,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Preview or send RLUSD (decimal string); the destination needs the issuer trust line."""
        return payments.send_rlusd(
            state,
            destination,
            amount,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    # -- trust lines ----------------------------------------------------------

    @tool("trust_set", _WRITE)
    @json_tool
    def trust_set(
        issuer: str,
        currency: str,
        limit: str,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a trust line with a limit (preview first)."""
        return trust_lines.trust_set(
            state,
            issuer,
            currency,
            limit,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("trust_raise", _WRITE)
    @json_tool
    def trust_raise(
        issuer: str,
        currency: str,
        limit: str,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Raise the limit of an existing trust line (preview first)."""
        return trust_lines.trust_raise(
            state,
            issuer,
            currency,
            limit,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("trust_remove", _WRITE)
    @json_tool
    def trust_remove(
        issuer: str,
        currency: str,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Remove a trust line by setting its limit to 0 (refused while a balance remains)."""
        return trust_lines.trust_remove(
            state,
            issuer,
            currency,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("trust_get", _READ)
    @json_tool
    def trust_get(address: str, issuer: str = "") -> dict[str, Any]:
        """Limit and balance per issuer and currency for one account."""
        return trust_lines.trust_get(state, address, issuer)

    # -- escrow ---------------------------------------------------------------

    @tool("escrow_create", _WRITE)
    @json_tool
    def escrow_create(
        destination: str,
        amount: str,
        work_order_id: str,
        wallet_ref: str,
        request_id: str,
        currency: str = "XRP",
        fulfillment: str = "",
        cancel_after: int = 0,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Lock XRP against a work order. Pass the preview's replay values back when executing."""
        return escrow.escrow_create(
            state,
            destination,
            amount,
            work_order_id,
            wallet_ref,
            request_id,
            currency=currency,
            fulfillment=fulfillment,
            cancel_after=cancel_after,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("escrow_release", _WRITE)
    @json_tool
    def escrow_release(
        owner: str,
        offer_sequence: int,
        condition: str,
        fulfillment: str,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Release an escrow on acceptance with the fulfillment."""
        return escrow.escrow_release(
            state,
            owner,
            offer_sequence,
            condition,
            fulfillment,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("escrow_refuse", _WRITE)
    @json_tool
    def escrow_refuse(
        owner: str,
        offer_sequence: int,
        condition: str,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Record a refusal and report when the escrow can be cancelled; cancels once CancelAfter has passed."""
        return escrow.escrow_refuse(
            state,
            owner,
            offer_sequence,
            condition,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("escrow_status", _READ)
    @json_tool
    def escrow_status(owner: str, condition: str) -> dict[str, Any]:
        """The escrow object, its cancel-after time and whether it is cancelable now."""
        return escrow.escrow_status(state, owner, condition)

    # -- DEX and AMM ----------------------------------------------------------

    @tool("offer_create", _WRITE)
    @json_tool
    def offer_create(
        taker_pays: str | dict[str, str],
        taker_gets: str | dict[str, str],
        wallet_ref: str,
        request_id: str,
        market: dict[str, float] | None = None,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Place a DEX offer (preview shows the engine's price impact when market stats are given)."""
        return dex.offer_create(
            state,
            taker_pays,
            taker_gets,
            wallet_ref,
            request_id,
            market=market,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("offer_cancel", _WRITE)
    @json_tool
    def offer_cancel(
        offer_sequence: int,
        wallet_ref: str,
        request_id: str,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Cancel one open DEX offer."""
        return dex.offer_cancel(
            state,
            offer_sequence,
            wallet_ref,
            request_id,
            execute=execute,
            confirmation=confirmation,
        )

    @tool("book_offers", _READ)
    @json_tool
    def book_offers(
        taker_gets: str | dict[str, str],
        taker_pays: str | dict[str, str],
        limit: int = 20,
    ) -> dict[str, Any]:
        """Order-book offers for one pair."""
        return dex.book_offers(state, taker_gets, taker_pays, limit)

    @tool("amm_swap", _WRITE)
    @json_tool
    def amm_swap(
        deliver: str | dict[str, str],
        send_max: str | dict[str, str],
        wallet_ref: str,
        request_id: str,
        market: dict[str, float] | None = None,
        execute: bool = False,
        confirmation: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Swap through ledger paths (a Payment with SendMax and Paths); refused with NO_PATH when none exists."""
        return dex.amm_swap(
            state,
            deliver,
            send_max,
            wallet_ref,
            request_id,
            market=market,
            execute=execute,
            confirmation=confirmation,
        )

    # -- account reads --------------------------------------------------------

    @tool("account_info", _READ)
    @json_tool
    def account_info(address: str) -> dict[str, Any]:
        """Ledger account_info for one address."""
        return account.account_info(state.client(), address)

    @tool("balances", _READ)
    @json_tool
    def balances(address: str) -> dict[str, Any]:
        """XRP balance and trust-line balances for one address, from the ledger."""
        client = state.client()
        return {
            "account_data": account.account_info(client, address)["account_data"],
            "lines": account.account_lines(client, address).get("lines", []),
        }

    @tool("offers", _READ)
    @json_tool
    def offers(address: str) -> dict[str, Any]:
        """Open DEX offers of one address."""
        return account.account_offers(state.client(), address)

    @tool("escrows", _READ)
    @json_tool
    def escrows(address: str) -> dict[str, Any]:
        """Escrow objects owned by one address."""
        return account.account_objects(state.client(), address, "escrow")

    # -- attribution, limits and halt ----------------------------------------

    @tool("audit_trail", _READ)
    @json_tool
    def audit_trail(address: str) -> dict[str, Any]:
        """Attributed transactions of one address: hash, tag, agent, request and ledger index."""
        return {"entries": attribution.audit_trail(state.client(), address)}

    @tool("spend_status", _READ)
    @json_tool
    def spend_status(address: str) -> dict[str, Any]:
        """Limits, the trailing 24-hour totals from the ledger trail, and the halt state."""
        client = state.client()
        out: dict[str, Any] = {
            "halted": state.risk_guard.is_halted,
            "breaker_open": state.governor.breaker_open,
            "network": client.network,
        }
        for currency in ("XRP", "RLUSD"):
            limits = risk.xrpl_limits(currency)
            out[currency] = {
                "per_tx": str(limits.per_tx) if limits else None,
                "daily": str(limits.daily) if limits else None,
                "trailing_24h": str(risk.trailing_24h(client, address, currency)),
            }
        return out

    @tool("halt", _HALT)
    @json_tool
    def halt(
        reason: str = "Manual kill switch via MCP", idempotency_key: str = ""
    ) -> dict[str, Any]:
        """Stop every outbound operation at once (the shared kill switch)."""
        return state.risk_guard.stop(reason)
