# workday-mcp

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-compatible-green.svg)](https://modelcontextprotocol.io)

MCP server for [Workday Staffing REST API](https://doc.workday.com/), the canonical HR + Finance enterprise platform powering employee records, organizations, and management hierarchies for thousands of mid-to-large operators worldwide.

As of May 2026 Workday does not ship an official MCP server. The closest public attempt is a CData JDBC wrapper that requires purchasing their proprietary driver. This is the first install-ready open-source Python MCP for Workday's Staffing API.

## The 5 tools

| Tool | Workday endpoint | Operation |
|---|---|---|
| `list_workers` | GET /staffing/v1/{tenant}/workers | List workers in the tenant, paginated. Read |
| `get_worker` | GET /staffing/v1/{tenant}/workers/{id} | Retrieve a worker's full profile. Read |
| `get_worker_managers` | GET /staffing/v1/{tenant}/workers/{id}/managers | Walk the management chain. Read |
| `list_organizations` | GET /staffing/v1/{tenant}/organizations | List organizations (supervisory, cost center, etc.). Read |
| `get_organization` | GET /staffing/v1/{tenant}/organizations/{id} | Retrieve an organization by ID. Read |

This release is **read-only by design**. Workday writes (job changes, comp changes, terminations) carry strong audit + business-process requirements that vary by tenant. A write release will ship once the read-only surface has community traction and an opt-in tenant for validation.

## Install

```bash
pip install workday-mcp
```

## Configure

```bash
export WORKDAY_SERVER="wd2-impl-services1.workday.com"   # your tenant's API server
export WORKDAY_TENANT="yourcompany"                       # your tenant name
export WORKDAY_BEARER_TOKEN="your-oauth-bearer-token"     # OAuth 2.0 token
export WORKDAY_API_VERSION="v1"                           # optional, default shown
```

The bearer token is obtained out-of-band via Workday's OAuth 2.0 flow on the operator's tenant. This MCP does NOT implement the OAuth dance; the operator's existing integration handles auth and passes the resulting bearer token via env var.

The full base URL the client builds is:
```
https://{WORKDAY_SERVER}/ccx/api/staffing/{WORKDAY_API_VERSION}/{WORKDAY_TENANT}/{endpoint}
```

## Run

```bash
workday-mcp
```

The server speaks MCP over stdio. Wire it into Claude Desktop, Cursor, Cline, Goose, Continue, Hermes, or any MCP-compatible client:

```json
{
  "mcpServers": {
    "workday": {
      "command": "workday-mcp",
      "env": {
        "WORKDAY_SERVER": "wd2-impl-services1.workday.com",
        "WORKDAY_TENANT": "yourcompany",
        "WORKDAY_BEARER_TOKEN": "your-token-here"
      }
    }
  }
}
```

## Example queries

Once wired, an agent can:

- "List the first 50 active workers in our Workday tenant."
- "Get worker WID 21001 and summarize their current role and position."
- "Walk the management chain above worker WID 21001 and return each manager's name and title."
- "List all supervisory organizations in the tenant."
- "Get organization ORG-100 and return its members + cost center."

## Why this matters

Workday is the system of record for HR + Finance at thousands of mid-to-large enterprises. AI agents doing employee lookup, org-aware routing, manager-chain analysis, headcount reporting, or HR-copilot workflows have to start from Workday's data, and until now that meant either a custom integration per tenant or the CData JDBC wrapper. This MCP makes it a one-config-block plug into any MCP-compatible agent.

The read-only-first stance is intentional. Workday writes touch comp, employment status, and tax records; the right path is to land read at operator scale, learn what writes operators actually want, and ship those behind explicit env gates with strong audit reporting.

## Build, test, ship

```bash
pip install -e ".[dev]"
pytest
python -m build
```

## License

MIT. See `LICENSE`.

## Author

Built by Ryan Hammer ([NoBanks Nearby](https://github.com/NoBanks)). One of 20+ production MCP servers shipped to github.com/NoBanks covering field service, commerce, communications, healthcare, dispatching, AI inference, life sciences, and HR.
