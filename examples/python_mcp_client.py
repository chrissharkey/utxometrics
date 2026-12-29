#!/usr/bin/env python3
"""Call the UTXO Metrics MCP server over Streamable HTTP with the standard library."""

import json
import urllib.request

MCP = "https://api.utxometrics.com/mcp"


def rpc(method, params=None, req_id=1):
    body = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        body["params"] = params
    req = urllib.request.Request(
        MCP,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "utxometrics-examples/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


tools = rpc("tools/list")["result"]["tools"]
print("Tools:", ", ".join(t["name"] for t in tools))

result = rpc("tools/call", {"name": "get_whale_movements", "arguments": {"min_btc": 500, "days": 7, "limit": 5}}, 2)
print(result["result"]["content"][0]["text"][:1500])
