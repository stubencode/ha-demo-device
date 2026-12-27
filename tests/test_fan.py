"""Tests for the fan."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import SOURCE_REAUTH
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from .conftest import FAN_URL

FAN = "fan.demo_device_fan"

pytestmark = pytest.mark.usefixtures("loaded_entry")


async def _call(hass: HomeAssistant, action: str) -> None:
    """Run a fan action like a click in the user interface."""
    await hass.services.async_call("fan", action, {"entity_id": FAN}, blocking=True)


async def test_turn_on_and_off(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, status: dict[str, Any]
) -> None:
    """The command reaches the device and the new state is shown at once."""
    assert hass.states.get(FAN).state == "off"

    for action, on in (("turn_on", True), ("turn_off", False)):
        aioclient_mock.clear_requests()
        aioclient_mock.post(FAN_URL, json={**status, "fan_on": on})
        await _call(hass, action)
        assert aioclient_mock.call_count == 1
        assert aioclient_mock.mock_calls[0][2] == {"on": on}
        assert hass.states.get(FAN).state == ("on" if on else "off")


async def test_device_not_reachable(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """A clear error is shown and the state does not change."""
    aioclient_mock.post(FAN_URL, exc=TimeoutError())
    with pytest.raises(HomeAssistantError) as error:
        await _call(hass, "turn_on")
    assert error.value.translation_key == "cannot_connect"
    assert hass.states.get(FAN).state == "off"


async def test_access_code_rejected(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """A rejected code leads to an error and the question for a new code."""
    aioclient_mock.post(FAN_URL, status=401)
    with pytest.raises(HomeAssistantError) as error:
        await _call(hass, "turn_on")
    await hass.async_block_till_done()
    assert error.value.translation_key == "invalid_auth"
    assert hass.states.get(FAN).state == "off"
    flows = hass.config_entries.flow.async_progress()
    assert [flow["context"]["source"] for flow in flows] == [SOURCE_REAUTH]
