"""Workday Staffing MCP Server."""

import json
import asyncio
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import WorkdayClient, WorkdayAPIError
from .schemas import (
    ListWorkersInput,
    GetWorkerInput,
    GetWorkerManagersInput,
    ListOrganizationsInput,
    GetOrganizationInput,
)


APP_NAME = "workday-mcp"
server = Server(APP_NAME)


def _build_workers_params(validated: ListWorkersInput) -> dict[str, Any]:
    """Build query params for /workers."""
    params: dict[str, Any] = {}
    if validated.limit is not None:
        params["limit"] = validated.limit
    if validated.offset is not None:
        params["offset"] = validated.offset
    if validated.active_only:
        params["activeOnly"] = "true"
    return params


def _build_organizations_params(validated: ListOrganizationsInput) -> dict[str, Any]:
    """Build query params for /organizations."""
    params: dict[str, Any] = {}
    if validated.limit is not None:
        params["limit"] = validated.limit
    if validated.offset is not None:
        params["offset"] = validated.offset
    if validated.organization_type is not None:
        params["organizationType"] = validated.organization_type
    return params


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Register all available MCP tools."""
    return [
        Tool(
            name="list_workers",
            description="List workers in the Workday tenant. Supports pagination via limit + offset (max 100 per page) and optional active_only filter to scope to active employees.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                    "offset": {"type": "integer", "minimum": 0},
                    "active_only": {"type": "boolean"}
                },
                "required": []
            }
        ),
        Tool(
            name="get_worker",
            description="Retrieve a worker's full profile by Workday Worker ID (WID). Returns identity, employment status, position, and primary organization assignments.",
            inputSchema={
                "type": "object",
                "properties": {
                    "worker_id": {"type": "string", "minLength": 1}
                },
                "required": ["worker_id"]
            }
        ),
        Tool(
            name="get_worker_managers",
            description="Walk the management chain for a worker. Returns the ordered list of managers above the worker in the supervisory organization.",
            inputSchema={
                "type": "object",
                "properties": {
                    "worker_id": {"type": "string", "minLength": 1}
                },
                "required": ["worker_id"]
            }
        ),
        Tool(
            name="list_organizations",
            description="List organizations in the Workday tenant (supervisory orgs, cost centers, locations, etc.). Optional organization_type filter scopes the result.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                    "offset": {"type": "integer", "minimum": 0},
                    "organization_type": {"type": "string"}
                },
                "required": []
            }
        ),
        Tool(
            name="get_organization",
            description="Retrieve a Workday organization by ID. Returns the organization name, type, hierarchy, and member roll-up.",
            inputSchema={
                "type": "object",
                "properties": {
                    "organization_id": {"type": "string", "minLength": 1}
                },
                "required": ["organization_id"]
            }
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Dispatch tool calls to their handlers."""
    client = WorkdayClient()
    try:
        if name == "list_workers":
            validated = ListWorkersInput(**arguments)
            params = _build_workers_params(validated)
            result = await client.get("/workers", params=params or None)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_worker":
            validated = GetWorkerInput(**arguments)
            result = await client.get(f"/workers/{validated.worker_id}")
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_worker_managers":
            validated = GetWorkerManagersInput(**arguments)
            result = await client.get(f"/workers/{validated.worker_id}/managers")
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_organizations":
            validated = ListOrganizationsInput(**arguments)
            params = _build_organizations_params(validated)
            result = await client.get("/organizations", params=params or None)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_organization":
            validated = GetOrganizationInput(**arguments)
            result = await client.get(f"/organizations/{validated.organization_id}")
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except WorkdayAPIError as e:
        return [TextContent(type="text", text=json.dumps({
            "error": "workday_api_error",
            "status_code": e.status_code,
            "message": e.message,
            "response_body": e.response_body,
        }))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
