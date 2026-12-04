"""chain_trades decodes logs from a local JSON-RPC node."""

from __future__ import annotations

import asyncio
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from emerald_exchange.mcp.mcp_chain_trades import (
    URL_SETTING,
    register_chain_trade_tools,
)
from tests.test_quant_bindings import _register

pytestmark = pytest.mark.spec("CONN-EMERALD-EXCHANGE-CONNECTOR-CONTENT-R002")

CONTRACT = "0x" + "11" * 20
SIGNATURE = "0x" + "aa" * 32
TOKEN_IN = "0x" + "00" * 12 + "22" * 20
TOKEN_OUT = "0x" + "00" * 12 + "33" * 20


def _word(value: int) -> str:
    return f"{value:064x}"


LOG = {
    "address": CONTRACT,
    "topics": [SIGNATURE, TOKEN_IN, TOKEN_OUT],
    "data": "0x" + _word(1000) + _word(2500) + _word(0),
    "blockNumber": "0x64",
    "blockHash": "0x" + "bb" * 32,
    "transactionHash": "0x" + "cc" * 32,
    "logIndex": "0x1",
}
LAYOUT = {
    "asset_in": ["topic", 1],
    "asset_out": ["topic", 2],
    "amount_in": ["data", 0],
    "amount_out": ["data", 1],
    "scale_in": 6,
    "scale_out": 18,
    "side_word": 2,
}


class _Node(BaseHTTPRequestHandler):
    reply: object = [LOG]
    requests: list = []

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        type(self).requests.append(body)
        payload = json.dumps({"jsonrpc": "2.0", "id": body["id"], "result": self.reply})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(payload.encode())

    def log_message(self, *args):
        return


@pytest.fixture
def node():
    _Node.requests = []
    _Node.reply = [LOG]
    server = HTTPServer(("127.0.0.1", 0), _Node)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def _call(tool):
    return json.loads(
        asyncio.run(
            tool(
                chain_id=1,
                contract_id=CONTRACT,
                from_block=100,
                to_block=105,
                event_signature=SIGNATURE,
                decoder_revision="r1",
                layout=LAYOUT,
            )
        )
    )


def test_tool_decodes_logs_from_local_rpc(node, monkeypatch):
    monkeypatch.setenv(URL_SETTING, node)
    tools = _register(register_chain_trade_tools)
    out = _call(tools["chain_trades"])
    assert len(out["trades"]) == 1
    trade = out["trades"][0]
    assert (trade["amount_in"], trade["amount_out"], trade["side"]) == (
        1000,
        2500,
        "buy",
    )
    assert trade["block_number"] == 100 and trade["contract"] == CONTRACT
    assert _Node.requests[0]["method"] == "eth_getLogs"


def test_unset_key_skips_registration_and_rpc_errors_refuse(node, monkeypatch):
    monkeypatch.delenv(URL_SETTING, raising=False)
    assert "chain_trades" not in _register(register_chain_trade_tools)

    monkeypatch.setenv(URL_SETTING, node)
    tool = _register(register_chain_trade_tools)["chain_trades"]
    _Node.reply = "not-a-list"
    refused = _call(tool)
    assert refused == {"error": "RPC_REPLY_MALFORMED", "trades": []}

    monkeypatch.setenv(URL_SETTING, "http://127.0.0.1:9")
    down = _call(_register(register_chain_trade_tools)["chain_trades"])
    assert down == {"error": "RPC_UNAVAILABLE", "trades": []}
