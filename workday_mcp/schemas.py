"""Pydantic v2 schemas for Workday MCP server."""

from typing import Annotated

from pydantic import BaseModel, Field


class ListWorkersInput(BaseModel):
    """Input schema for list_workers tool."""

    limit: Annotated[int | None, Field(default=None, ge=1, le=100, description="Page size, max 100")]
    offset: Annotated[int | None, Field(default=None, ge=0, description="Pagination offset")]
    active_only: Annotated[bool | None, Field(default=None, description="If true, filter to active employees only")]

    model_config = {"extra": "forbid"}


class GetWorkerInput(BaseModel):
    """Input schema for get_worker tool."""

    worker_id: Annotated[str, Field(min_length=1, description="Workday worker WID or employee ID")]

    model_config = {"extra": "forbid"}


class GetWorkerManagersInput(BaseModel):
    """Input schema for get_worker_managers tool."""

    worker_id: Annotated[str, Field(min_length=1, description="Workday worker WID")]

    model_config = {"extra": "forbid"}


class ListOrganizationsInput(BaseModel):
    """Input schema for list_organizations tool."""

    limit: Annotated[int | None, Field(default=None, ge=1, le=100)]
    offset: Annotated[int | None, Field(default=None, ge=0)]
    organization_type: Annotated[str | None, Field(default=None, description="Optional filter, e.g. 'Supervisory_Organization'")]

    model_config = {"extra": "forbid"}


class GetOrganizationInput(BaseModel):
    """Input schema for get_organization tool."""

    organization_id: Annotated[str, Field(min_length=1, description="Workday organization WID")]

    model_config = {"extra": "forbid"}
