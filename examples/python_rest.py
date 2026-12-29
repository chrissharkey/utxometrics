#!/usr/bin/env python3
"""UTXO Metrics REST examples using only the Python standard library."""

import json
import os
import urllib.request

API = "https://api.utxometrics.com"


def get(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/json", "User-Agent": "utxometrics-examples/1.0"})
    key = os.environ.get("UTXO_METRICS_API_KEY")
    if key:
        req.add_header("X-API-Key", key)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


fees = get("/v1/mempool/fees")
print("Mempool txs:", fees["mempool_tx_count"], "| fast fee sat/vB:", fees["recommended_sat_vb"]["fast_2_blocks"])

mvrv = get("/v1/metrics/mvrv-zscore?limit=1")
latest = mvrv["latest"]
print("MVRV:", latest["mvrv"], "| Z-Score:", latest["mvrv_zscore"], "| Realized price:", latest["realized_price"])

whales = get("/v1/whales/recent?min_btc=100&limit=5&exclude_self_change=true")
print(json.dumps(whales, indent=2)[:1500])
