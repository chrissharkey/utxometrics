# Installing the UTXO Metrics MCP server

UTXO Metrics is a hosted, read-only Bitcoin on-chain analytics MCP server.

## Remote (preferred)

Endpoint: `https://api.utxometrics.com/mcp` (Streamable HTTP, JSON-RPC 2.0).
No key is needed for anonymous use (20 requests/minute per IP). For higher limits, send a free key
from https://utxometrics.com/signup in the `X-API-Key` header.

## Local stdio bridge (for clients that only launch local servers)

1. Clone this repository.
2. Requires Python 3.8 or newer. No packages to install.
3. Configure the client to run:

   ```json
   {
     "mcpServers": {
       "utxometrics": {
         "command": "python3",
         "args": ["/absolute/path/to/utxometrics/src/utxometrics_mcp_stdio.py"]
       }
     }
   }
   ```

4. Optional: set `UTXO_METRICS_API_KEY` in `env` to a free key.
5. Verify by asking the client to list tools; it should show 12 read-only tools such as `get_mempool_fees`.
