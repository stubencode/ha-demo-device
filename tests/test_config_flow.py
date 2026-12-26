"""Tests for the setup dialog."""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

from aiohttp import ClientConnectionError
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.demo_device.const import DOMAIN

from .conftest import STATUS_URL, USER_INPUT


async def _submit(hass: HomeAssistant, user_input: dict[str, Any]) -> dict[str, Any]:
    """Open the setup dialog and submit it."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {}
    return await hass.config_entries.flow.async_configure(result["flow_id"], user_input)


async def test_success(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, status: dict[str, Any]
) -> None:
    """The device can be set up. Spaces around the host are removed."""
    aioclient_mock.get(STATUS_URL, json=status)
    result = await _submit(hass, {**USER_INPUT, "host": " 192.0.2.10 "})
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Demo Device"
    assert result["data"] == USER_INPUT
    assert result["result"].unique_id == "demo-0001"
    headers = aioclient_mock.mock_calls[0][3]
    assert headers["Authorization"] == "Bearer test-code"


@pytest.mark.parametrize(
    ("answer", "error"),
    [
        ({"status": 401}, "invalid_auth"),
        ({"status": 500}, "cannot_connect"),
        ({"exc": ClientConnectionError()}, "cannot_connect"),
        ({"exc": TimeoutError()}, "cannot_connect"),
        ({"text": "no json"}, "cannot_connect"),
        ({"json": {"something": "else"}}, "cannot_connect"),
        ({"json": []}, "cannot_connect"),
    ],
)
async def test_error_and_retry(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: dict[str, Any],
    answer: dict[str, Any],
    error: str,
) -> None:
    """Errors are shown, and a second try can succeed."""
    aioclient_mock.get(STATUS_URL, **answer)
    result = await _submit(hass, USER_INPUT)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}

    aioclient_mock.clear_requests()
    aioclient_mock.get(STATUS_URL, json=status)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


@pytest.mark.parametrize("host", ["http://192.0.2.10", "192.0.2.10:8765", "a/b", ""])
async def test_invalid_host(hass: HomeAssistant, host: str) -> None:
    """Only a plain hostname or IP address is accepted."""
    result = await _submit(hass, {**USER_INPUT, "host": host})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"host": "invalid_host"}


async def test_unexpected_error(hass: HomeAssistant) -> None:
    """Unknown errors do not crash the dialog."""
    with patch(
        "custom_components.demo_device.config_flow.DemoDeviceClient.async_get_status",
        side_effect=RuntimeError,
    ):
        result = await _submit(hass, USER_INPUT)
    assert result["errors"] == {"base": "unknown"}


async def test_already_configured(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """The same device cannot be added twice."""
    entry.add_to_hass(hass)
    aioclient_mock.get(STATUS_URL, json=status)
    result = await _submit(hass, USER_INPUT)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reauth(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """A new access code can be entered, also after a wrong one."""
    entry.add_to_hass(hass)
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"

    aioclient_mock.get(STATUS_URL, status=401)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"access_token": "wrong"}
    )
    assert result["errors"] == {"base": "invalid_auth"}

    aioclient_mock.clear_requests()
    aioclient_mock.get(STATUS_URL, json=status)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"access_token": "new-code"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.data == {**USER_INPUT, "access_token": "new-code"}
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1


async def test_reauth_wrong_device(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """The access code is not saved if another device answers."""
    entry.add_to_hass(hass)
    result = await entry.start_reauth_flow(hass)
    status["device"]["id"] = "demo-0002"
    aioclient_mock.get(STATUS_URL, json=status)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"access_token": "new-code"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "wrong_device"
    assert entry.data == USER_INPUT
