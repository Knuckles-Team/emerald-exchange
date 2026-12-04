"""The chain trade log tool: decoded EVM trades for one contract and block range.

CONCEPT:EX-AHE.harness.ee-8. ``chain_trades`` reads logs from the node named by
``EMERALD_CHAIN_RPC_URL`` through the SDK governed HTTP client and decodes them
with ``scion_sdk.adapters.evm_chain``. There is no default endpoint: without the
key the tool is not registered. The endpoint is operator configuration, never
agent input, and is never returned. Reads only.
"""

from __future__ import annotations

import itertools
import json
import logging
from typing import Any

logger = logging.getLogger(__name__)

URL_SETTING = "EMERALD_CHAIN_RPC_URL"


async def read_chain_trades(
    url: str,
    chain_id: int,
    contract_id: str,
    from_block: int,
    to_block: int,
    event_signature: str,
    decoder_revision: str,
    layout: dict[str, Any],
) -> dict[str, Any]:
    """Read and decode one bounded block range; refusals carry a closed code."""
    from scion_sdk.adapters.event_errors import ChainLogRefused
    from scion_sdk.adapters.evm_chain import (
        EvmFieldLayout,
        EvmLogDescriptor,
        read_trade_logs,
    )
    from scion_sdk.http.client import HttpClientOptions, build_http_client

    descriptor = EvmLogDescriptor(
        chain_id=chain_id,
        contract=contract_id,
        event_signature=event_signature,
        decoder_revision=decoder_revision,
        first_block=from_block,
        last_block=to_block,
        layout=EvmFieldLayout.model_validate(layout),
    )
    counter = itertools.count(1)
    client = build_http_client(HttpClientOptions(base_url=url), async_=True)

    async def rpc(method: str, params: list[Any]) -> Any:
        response = await client.post(
            url,
            json={
                "jsonrpc": "2.0",
                "id": next(counter),
                "method": method,
                "params": params,
            },
        )
        response.raise_for_status()
        body = response.json()
        if not isinstance(body, dict) or "result" not in body:
            raise ChainLogRefused("RPC_REPLY_MALFORMED")
        return body["result"]

    try:
        trades, rejected = await read_trade_logs(rpc, descriptor)
    except ChainLogRefused as refused:
        return {"error": refused.reason, "trades": []}
    except Exception as exc:  # transport failure: no endpoint, no body
        logger.error("Operation failed: error_type=%s", type(exc).__name__)
        return {"error": "RPC_UNAVAILABLE", "trades": []}
    finally:
        await client.aclose()
    return {
        "trades": [t.model_dump(mode="json") for t in trades],
        "rejected": [r.reason for r in rejected],
    }


def register_chain_trade_tools(mcp: Any) -> None:
    """Register ``chain_trades``; skipped when no node endpoint is configured."""
    from scion_sdk.config import setting

    url = str(setting(URL_SETTING, "") or "")
    if not url:
        return

    @mcp.tool(tags=["chain"])
    async def chain_trades(
        chain_id: int,
        contract_id: str,
        from_block: int,
        to_block: int,
        event_signature: str,
        decoder_revision: str,
        layout: dict[str, Any],
    ) -> str:
        """Decoded EVM trade logs for one contract over a bounded block range. CONCEPT:EX-AHE.harness.ee-8

        ``layout`` names where each trade field sits in the log (topic or data
        word); ``event_signature`` is the event topic hash. Returns
        ``{"trades": [...], "rejected": [...]}``, or a closed refusal code.
        """
        return json.dumps(
            await read_chain_trades(
                url,
                chain_id,
                contract_id,
                from_block,
                to_block,
                event_signature,
                decoder_revision,
                layout,
            )
        )
