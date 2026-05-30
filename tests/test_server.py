"""Smoke tests for workday-mcp."""

import os
from unittest.mock import patch

import pytest

from workday_mcp.schemas import (
    GetOrganizationInput,
    GetWorkerInput,
    GetWorkerManagersInput,
    ListOrganizationsInput,
    ListWorkersInput,
)
from workday_mcp.server import (
    _build_organizations_params,
    _build_workers_params,
    list_tools,
)


@pytest.mark.asyncio
async def test_list_tools_registers_five_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {
        "list_workers",
        "get_worker",
        "get_worker_managers",
        "list_organizations",
        "get_organization",
    }


def test_list_workers_all_optional():
    inp = ListWorkersInput()
    assert inp.limit is None
    assert inp.offset is None
    assert inp.active_only is None


def test_list_workers_with_active_only():
    inp = ListWorkersInput(active_only=True, limit=50)
    assert inp.active_only is True
    assert inp.limit == 50


def test_list_workers_rejects_oversize_limit():
    with pytest.raises(Exception):
        ListWorkersInput(limit=200)


def test_get_worker_requires_id():
    inp = GetWorkerInput(worker_id="WID-21001")
    assert inp.worker_id == "WID-21001"
    with pytest.raises(Exception):
        GetWorkerInput(worker_id="")


def test_get_worker_managers_requires_id():
    inp = GetWorkerManagersInput(worker_id="WID-21001")
    assert inp.worker_id == "WID-21001"


def test_list_organizations_with_type_filter():
    inp = ListOrganizationsInput(organization_type="Supervisory_Organization", limit=25)
    assert inp.organization_type == "Supervisory_Organization"


def test_get_organization_validates():
    inp = GetOrganizationInput(organization_id="ORG-100")
    assert inp.organization_id == "ORG-100"


def test_build_workers_params_empty():
    inp = ListWorkersInput()
    assert _build_workers_params(inp) == {}


def test_build_workers_params_with_filters():
    inp = ListWorkersInput(limit=50, offset=100, active_only=True)
    params = _build_workers_params(inp)
    assert params == {"limit": 50, "offset": 100, "activeOnly": "true"}


def test_build_workers_params_active_only_false_omits():
    inp = ListWorkersInput(active_only=False)
    params = _build_workers_params(inp)
    assert "activeOnly" not in params


def test_build_organizations_params_with_type():
    inp = ListOrganizationsInput(limit=10, organization_type="Cost_Center")
    params = _build_organizations_params(inp)
    assert params == {"limit": 10, "organizationType": "Cost_Center"}


def test_client_requires_all_env_vars():
    from workday_mcp.client import WorkdayClient

    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="WORKDAY_SERVER"):
            WorkdayClient()

    with patch.dict(os.environ, {"WORKDAY_SERVER": "x.workday.com"}, clear=True):
        with pytest.raises(ValueError, match="WORKDAY_TENANT"):
            WorkdayClient()

    with patch.dict(
        os.environ,
        {"WORKDAY_SERVER": "x.workday.com", "WORKDAY_TENANT": "acme"},
        clear=True,
    ):
        with pytest.raises(ValueError, match="WORKDAY_BEARER_TOKEN"):
            WorkdayClient()


def test_client_builds_correct_base_url():
    from workday_mcp.client import WorkdayClient

    with patch.dict(
        os.environ,
        {
            "WORKDAY_SERVER": "wd2-impl-services1.workday.com",
            "WORKDAY_TENANT": "acme",
            "WORKDAY_BEARER_TOKEN": "tok-abc",
        },
        clear=True,
    ):
        client = WorkdayClient()
        assert client._base_url == "https://wd2-impl-services1.workday.com/ccx/api/staffing/v1/acme"
