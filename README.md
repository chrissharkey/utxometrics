<p align="center">
  <img src="assets/icon-512.png" alt="UTXO Metrics logo" width="96" height="96">
</p>

# UTXO Metrics — Bitcoin On-Chain Analytics API & MCP Server

**See what Bitcoin is doing under the hood.** [UTXO Metrics](https://utxometrics.com) turns raw blockchain data from a Bitcoin full node into live charts and clean JSON: whale transfers, dormant coins waking up, UTXO changes, mempool fees, and market-cycle indicators such as MVRV Z-Score, Realized Price, SOPR, Puell Multiple and Coin Days Destroyed.

This repository contains:

- setup instructions for the hosted **UTXO Metrics MCP server** (`https://api.utxometrics.com/mcp`) for Claude, ChatGPT, Cursor, VS Code and other MCP clients
- a small **stdio bridge** (`src/utxometrics_mcp_stdio.py`) for MCP clients that only launch local servers
- copy-paste **examples** for the REST API and MCP endpoint
- the MCP Registry manifest (`server.json`)

Everything is **Bitcoin-only** and **read-only**. The API never asks for keys, seed phrases or wallet access and cannot move funds.

| | |
| --- | --- |
| Website & live terminal | https://utxometrics.com |
| API documentation | https://utxometrics.com/docs |
| MCP setup guide | https://utxometrics.com/mcp |
| MCP endpoint | `https://api.utxometrics.com/mcp` (Streamable HTTP, JSON-RPC 2.0) |
| REST base URL | `https://api.utxometrics.com` |
| OpenAPI spec | https://api.utxometrics.com/openapi.json |
| Live WebSocket | `wss://api.utxometrics.com/v1/ws/live` (compact binary frames) |
| Methodology & formulas | https://utxometrics.com/methodology |
| Status | https://utxometrics.com/status |
| Contact | hello@utxometrics.com |

## What you can query

- **Whales:** large transfers with 24h/7d/30d summaries, Coin Days Destroyed, coin age, and a heuristic classification (`whale_transfer`, `consolidation`, `distribution`, `dormant_whale`), with optional self-change filtering.
- **Dormant coins:** old UTXOs moving again (5y+, 10y+, Satoshi-era 2009–2011), with creation block, creation date, age in years and CDD.
- **Valuation & cycles:** MVRV, MVRV Z-Score, Realized Price vs spot, SOPR, Puell Multiple, NUPL, NVT.
- **Fees & mempool:** live mempool size, recommended fee rates, block fee percentiles (p10–p90) and miner fee share of the block reward.
- **Mining & difficulty:** hashrate, Difficulty Ribbon (9/25/60/128/200-day averages) and the next retarget countdown.
- **Blocks & network:** latest blocks, individual blocks, sync status and indexed range.

Every formula is published at https://utxometrics.com/methodology.

## MCP server

The MCP server speaks Streamable HTTP and exposes **12 read-only tools**. Each tool is annotated `readOnlyHint: true` and `destructiveHint: false`.

| Tool | Parameters | What it returns |
| --- | --- | --- |
| `get_network_status` | – | Mainnet sync status, block height, headers, difficulty, indexed range |
| `get_latest_blocks` | `limit` (1–50, default 5) | Latest indexed blocks with fee percentiles, tx counts and whale activity |
| `get_mempool_fees` | – | Live mempool size and recommended fee rates in sat/vB |
| `get_whale_transactions` | `min_btc` (default 100), `limit` (1–50) | Recent large whale transactions above a BTC threshold |
| `get_whale_movements` | `min_btc`, `limit`, `days`, `exclude_self_change` | Classified whale movements with summaries, CDD and coin age |
| `get_dormant_wallet_spends` | `min_age_days`, `min_btc`, `limit`, `days` | Dormant 5y+/10y+/Satoshi-era coins moving again |
| `get_mvrv_zscore` | `limit` (default 90) | MVRV Z-Score, MVRV ratio, Realized Price vs spot, market vs realized cap |
| `get_puell_multiple` | `limit` (default 90) | Puell Multiple (daily issuance USD ÷ 365-day average) |
| `get_difficulty_ribbon` | `limit` (default 90) | Hashrate (EH/s), Difficulty Ribbon averages, next retarget |
| `get_fee_pressure` | `limit` (default 90) | Block fee-rate percentiles and miner fee share |
| `get_retarget_status` | – | 2,016-block retarget countdown, average block interval, estimated adjustment |
| `get_daily_metrics` | `limit` (default 14) | Daily series: SOPR, MVRV, CDD, fees, whale volume |

Tool names and parameters above were read from the live `tools/list` response.

### Connect from Claude

**Claude Desktop** (via [`mcp-remote`](https://www.npmjs.com/package/mcp-remote)). Add to `claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "utxometrics": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://api.utxometrics.com/mcp"]
    }
  }
}
```

**Claude.ai / Claude Code custom connector:** add a custom connector with the URL `https://api.utxometrics.com/mcp`. In Claude Code:

```bash
claude mcp add --transport http utxometrics https://api.utxometrics.com/mcp
```

### Connect from ChatGPT

In ChatGPT, enable developer mode and add a custom connector / app that points to the remote MCP server URL `https://api.utxometrics.com/mcp` (Streamable HTTP). Anonymous access works without sign-in. Developers using the OpenAI Agents SDK can register the same URL as a hosted MCP server.

### Connect from Cursor

Add to `.cursor/mcp.json` in your project, or to your global Cursor MCP settings:

```json
{
  "mcpServers": {
    "utxometrics": {
      "url": "https://api.utxometrics.com/mcp"
    }
  }
}
```

### Connect from VS Code (GitHub Copilot)

Add to `.vscode/mcp.json`:

```json
{
  "servers": {
    "utxometrics": {
      "type": "http",
      "url": "https://api.utxometrics.com/mcp"
    }
  }
}
```

### Other clients

Any MCP client that supports remote Streamable HTTP servers can connect to `https://api.utxometrics.com/mcp`. Clients that only support local stdio servers can use `mcp-remote` or the bridge below.

### Optional: local stdio bridge

`src/utxometrics_mcp_stdio.py` forwards newline-delimited JSON-RPC from stdio to the hosted server. It needs Python 3.8+ and no third-party packages.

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

Set `UTXO_METRICS_API_KEY` in the `env` block to use a free key. See [`llms-install.md`](llms-install.md).

### Try it with curl

```bash
curl -sS -X POST https://api.utxometrics.com/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

curl -sS -X POST https://api.utxometrics.com/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_mvrv_zscore","arguments":{"limit":7}}}'
```

### Example questions to ask your assistant

- "What fee should I pay to get a Bitcoin transaction confirmed in the next couple of blocks?"
- "Have any coins older than 10 years moved this month?"
- "Show me whale transfers over 500 BTC this week and tell me which look like exchange reshuffles."
- "Where is the MVRV Z-Score now compared with the realized price?"
- "How many blocks until the next difficulty adjustment, and is it likely to go up or down?"

## Authentication and free tier

| Access | Limit | History per call |
| --- | --- | --- |
| Anonymous (no key) | 20 requests/minute per IP | up to 365 days |
| Free key (€0/month) | 60 requests/minute, 50,000 requests/month | up to 365 days |
| Builder (€19/month) | 300 requests/minute, 1,000,000 requests/month | full history |
| Pro (€99/month) | 1,200 requests/minute, 10,000,000 requests/month | full history |

Get a free key at https://utxometrics.com/signup, or create one programmatically:

```bash
curl -sS -X POST https://api.utxometrics.com/v1/keys/signup \
  -H 'Content-Type: application/json' \
  -d '{"email":"you@example.com","label":"my-app"}'
```

Send the key as `X-API-Key: utxo_live_...` or `Authorization: Bearer utxo_live_...`. The MCP endpoint also supports optional OAuth 2.1 sign-in (discovery: https://api.utxometrics.com/.well-known/oauth-protected-resource). When a limit is reached the API returns HTTP 429 with `Retry-After`. Plan details: https://utxometrics.com/pricing.

To add a key in Claude Desktop through `mcp-remote`:

```json
{
  "mcpServers": {
    "utxometrics": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://api.utxometrics.com/mcp", "--header", "X-API-Key: utxo_live_YOUR_FREE_KEY"]
    }
  }
}
```

## REST API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/v1/health` | Engine health and indexed height |
| GET | `/v1/network/status` | Mainnet height, headers, sync progress |
| GET | `/v1/blocks/latest?limit=10` | Latest indexed blocks |
| GET | `/v1/blocks/{height}` | One indexed block |
| GET | `/v1/mempool/fees` | Mempool size and fee estimates |
| GET | `/v1/mempool/stats?limit=24` | Recent mempool snapshots |
| GET | `/v1/metrics/overview` | Aggregate indexed statistics |
| GET | `/v1/metrics/daily?limit=30` | Daily on-chain series |
| GET | `/v1/metrics/mvrv?limit=365` | MVRV ratio, market cap, realized cap |
| GET | `/v1/metrics/mvrv-zscore?limit=365` | MVRV Z-Score, Realized Price vs spot |
| GET | `/v1/metrics/sopr?limit=365` | SOPR |
| GET | `/v1/metrics/puell?limit=365` | Puell Multiple |
| GET | `/v1/metrics/cdd?limit=365` | Coin Days Destroyed |
| GET | `/v1/metrics/difficulty-ribbon?limit=365` | Hashrate and Difficulty Ribbon |
| GET | `/v1/metrics/fee-pressure?limit=365` | Fee percentiles and miner fee share |
| GET | `/v1/metrics/retarget` | Difficulty retarget countdown |
| GET | `/v1/metrics/hodl-waves` | UTXO age-band status |
| GET | `/v1/whales/recent?min_btc=100&limit=25` | Classified large whale movements |
| GET | `/v1/whales/dormant?min_age_days=1825&min_btc=10` | Dormant coins waking up |
| POST | `/v1/keys/signup` | Create a free API key |
| POST | `/v1/webhooks/whales` | Register a whale alert webhook (API key required) |
| POST | `/mcp` | MCP JSON-RPC 2.0 |
| WSS | `/v1/ws/live` | Binary live stream |

Full reference: https://utxometrics.com/docs · Swagger UI: https://api.utxometrics.com/docs

### Example queries

```bash
# Current mempool fees
curl -sS https://api.utxometrics.com/v1/mempool/fees

# MVRV Z-Score for the last year
curl -sS "https://api.utxometrics.com/v1/metrics/mvrv-zscore?limit=365"

# Whale movements over 100 BTC, ignoring self-change
curl -sS "https://api.utxometrics.com/v1/whales/recent?min_btc=100&limit=10&exclude_self_change=true"

# Dormant coins older than 5 years that moved recently
curl -sS "https://api.utxometrics.com/v1/whales/dormant?min_age_days=1825&min_btc=10&limit=10"
```

More in [`examples/`](examples): shell, Python REST and Python MCP clients, plus client config files.

## Live charts

- Whale tracker: https://utxometrics.com/bitcoin-whale-tracker
- Dormant wallets: https://utxometrics.com/dormant-bitcoin-wallets
- Mempool: https://utxometrics.com/bitcoin-mempool
- MVRV Z-Score: https://utxometrics.com/mvrv-z-score
- Bitcoin fee estimator: https://utxometrics.com/bitcoin-fee-estimator
- State of the Bitcoin network report: https://utxometrics.com/reports/bitcoin-on-chain-state
- All metrics: https://utxometrics.com/metrics
- Daily research briefs: https://utxometrics.com/research

## Glama listing

The hosted server is listed as a Glama connector: [UTXO Metrics on Glama](https://glama.ai/mcp/connectors/com.utxometrics/utxometrics). You can browse its tools, check its quality score and test it online with the MCP Inspector before connecting it.

[![UTXO Metrics MCP connector](https://glama.ai/mcp/connectors/com.utxometrics/utxometrics/badges/score.svg)](https://glama.ai/mcp/connectors/com.utxometrics/utxometrics)

It is also published in the [official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=com.utxometrics/utxometrics) as `com.utxometrics/utxometrics`.

## Disclaimer

UTXO Metrics provides data for research and information only. Nothing it returns is financial advice. Large transfers are often exchanges or custodians moving funds between their own wallets.

## License

The examples, client configurations and stdio bridge in this repository are released under the [MIT License](LICENSE). Use of the hosted API and MCP server is governed by the [UTXO Metrics terms](https://utxometrics.com/terms).

Questions: [hello@utxometrics.com](mailto:hello@utxometrics.com)
