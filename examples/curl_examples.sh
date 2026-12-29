#!/usr/bin/env bash
# UTXO Metrics — REST and MCP examples. Anonymous calls work (20 requests/minute per IP).
# Set UTXO_METRICS_API_KEY to a free key for higher limits.
set -euo pipefail

API="https://api.utxometrics.com"
AUTH=()
if [[ -n "${UTXO_METRICS_API_KEY:-}" ]]; then
  AUTH=(-H "X-API-Key: ${UTXO_METRICS_API_KEY}")
fi

# Create a free API key (no browser needed). The key is shown only once.
# curl -sS -X POST "$API/v1/keys/signup" -H 'Content-Type: application/json' \
#   -d '{"email":"you@example.com","label":"examples"}'

echo "== Network status"
curl -sS "${AUTH[@]}" "$API/v1/network/status"; echo

echo "== Mempool fees"
curl -sS "${AUTH[@]}" "$API/v1/mempool/fees"; echo

echo "== Latest blocks"
curl -sS "${AUTH[@]}" "$API/v1/blocks/latest?limit=3"; echo

echo "== MVRV Z-Score, last 30 days"
curl -sS "${AUTH[@]}" "$API/v1/metrics/mvrv-zscore?limit=30"; echo

echo "== Whale movements over 100 BTC, last 7 days"
curl -sS "${AUTH[@]}" "$API/v1/whales/recent?min_btc=100&limit=10&exclude_self_change=true"; echo

echo "== Dormant coins (5y+) waking up"
curl -sS "${AUTH[@]}" "$API/v1/whales/dormant?min_age_days=1825&min_btc=10&limit=10"; echo

echo "== MCP: list tools"
curl -sS "${AUTH[@]}" -X POST "$API/mcp" -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'; echo

echo "== MCP: call get_mempool_fees"
curl -sS "${AUTH[@]}" -X POST "$API/mcp" -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_mempool_fees","arguments":{}}}'; echo
