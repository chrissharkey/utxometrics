#!/usr/bin/env python3
"""UTXO Metrics MCP stdio bridge.

Lets MCP clients that only launch local (stdio) servers use the hosted,
read-only UTXO Metrics MCP server at https://api.utxometrics.com/mcp.

It reads newline-delimited JSON-RPC messages from stdin, forwards each one
over HTTPS, and writes the JSON-RPC responses to stdout. Notifications
(messages without an "id") are forwarded and produce no output.

No third-party packages are required (Python 3.8+).

Environment variables:
  UTXO_METRICS_API_KEY   Optional free API key (utxo_live_...) for higher limits.
  UTXO_METRICS_MCP_URL   Optional endpoint override (default: the hosted server).
"""

import json
import os
import sys
import urllib.error
import urllib.request

__version__ = "0.2.0"

ENDPOINT = os.environ.get("UTXO_METRICS_MCP_URL", "https://api.utxometrics.com/mcp")
API_KEY = os.environ.get("UTXO_METRICS_API_KEY", "").strip()
TIMEOUT = float(os.environ.get("UTXO_METRICS_TIMEOUT", "60"))


def log(msg):
    print(f"[utxometrics-mcp] {msg}", file=sys.stderr, flush=True)


def post(payload):
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": f"utxometrics-mcp-stdio/{__version__}",
    }
    if API_KEY:
        headers["X-API-Key"] = API_KEY
    req = urllib.request.Request(
        ENDPOINT, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read().decode("utf-8")
            ctype = resp.headers.get("Content-Type", "")
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", "replace")
        ctype = err.headers.get("Content-Type", "") if err.headers else ""
        if not body.strip():
            raise RuntimeError(f"HTTP {err.code}") from err
    except urllib.error.URLError as err:
        raise RuntimeError(f"network error: {err.reason}") from err

    if not body.strip():
        return []
    if "text/event-stream" in ctype:
        out = []
        for line in body.splitlines():
            if line.startswith("data:"):
                data = line[5:].strip()
                if data:
                    out.append(json.loads(data))
        return out
    parsed = json.loads(body)
    return parsed if isinstance(parsed, list) else [parsed]


def error_response(req_id, message):
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": message}}


def emit(msg):
    sys.stdout.write(json.dumps(msg, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def main():
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            emit({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        messages = payload if isinstance(payload, list) else [payload]
        expects_reply = any(isinstance(m, dict) and "id" in m for m in messages)
        try:
            replies = post(payload)
        except Exception as err:  # noqa: BLE001 - report any failure to the client
            log(str(err))
            if expects_reply:
                for m in messages:
                    if isinstance(m, dict) and "id" in m:
                        emit(error_response(m["id"], f"UTXO Metrics upstream error: {err}"))
            continue
        if not expects_reply:
            continue
        for reply in replies:
            if isinstance(reply, dict) and ("result" in reply or "error" in reply):
                emit(reply)


if __name__ == "__main__":
    main()
