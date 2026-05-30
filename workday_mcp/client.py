"""Workday Staffing REST API client."""

import os
from typing import Any

import httpx

WORKDAY_SERVER_ENV = "WORKDAY_SERVER"
WORKDAY_TENANT_ENV = "WORKDAY_TENANT"
WORKDAY_BEARER_TOKEN_ENV = "WORKDAY_BEARER_TOKEN"
WORKDAY_API_VERSION_ENV = "WORKDAY_API_VERSION"

WORKDAY_API_VERSION_DEFAULT = "v1"
WORKDAY_SERVICE_STAFFING = "staffing"


class WorkdayAPIError(Exception):
    """Raised when the Workday Staffing API returns an error."""

    def __init__(self, message: str, status_code: int | None = None, response_body: dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_body = response_body


class WorkdayClient:
    """Async client for Workday Staffing REST API.

    Workday endpoints are tenant-scoped under a per-customer server:
    https://{server}/ccx/api/{service}/{version}/{tenant}/{endpoint}

    The bearer token must be obtained out-of-band via OAuth 2.0 (Workday's
    Authorization Code or Refresh Token flow on the operator's tenant).
    """

    def __init__(self):
        server = os.environ.get(WORKDAY_SERVER_ENV)
        if not server:
            raise ValueError(
                "WORKDAY_SERVER environment variable is required (e.g. wd2-impl-services1.workday.com)"
            )
        tenant = os.environ.get(WORKDAY_TENANT_ENV)
        if not tenant:
            raise ValueError("WORKDAY_TENANT environment variable is required")
        token = os.environ.get(WORKDAY_BEARER_TOKEN_ENV)
        if not token:
            raise ValueError("WORKDAY_BEARER_TOKEN environment variable is required")

        api_version = os.environ.get(WORKDAY_API_VERSION_ENV, WORKDAY_API_VERSION_DEFAULT)
        if not api_version.startswith("v"):
            api_version = f"v{api_version}"

        self._server = server
        self._tenant = tenant
        self._token = token
        self._api_version = api_version
        self._base_url = f"https://{server}/ccx/api/{WORKDAY_SERVICE_STAFFING}/{api_version}/{tenant}"
        self._client: httpx.AsyncClient | None = None

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/json",
        }

    async def _get_http(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self._base_url,
                headers=self._headers(),
                timeout=httpx.Timeout(45.0, connect=10.0),
            )
        return self._client

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        try:
            body = response.json() if response.content else {"success": True}
        except Exception:
            body = {"raw": response.text}

        if response.status_code >= 400:
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After", "30")
                try:
                    retry_seconds = int(retry_after)
                except ValueError:
                    retry_seconds = 30
                return {"error": "rate_limited", "retry_after_seconds": retry_seconds}
            raise WorkdayAPIError(
                message=f"Workday API error: {response.status_code}",
                status_code=response.status_code,
                response_body=body,
            )
        return body

    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        client = await self._get_http()
        response = await client.get(path, params=params)
        return self._handle_response(response)
