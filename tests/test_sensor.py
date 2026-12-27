"""Tests for temperature and humidity."""

from __future__ import annotations

from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_REAUTH
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.demo_device.const import DOMAIN
from custom_components.demo_device.coordinator import UPDATE_INTERVAL

from .conftest import STATUS_URL

TEMPERATURE = "sensor.demo_device_temperature"
HUMIDITY = "sensor.demo_device_humidity"


@pytest.fixture
async def loaded_entry(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: dict[str, Any],
    entry: MockConfigEntry,
) -> MockConfigEntry:
    """Start the integration with a working device."""
    aioclient_mock.get(STATUS_URL, json=status)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _next_update(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Jump to the next regular update."""
    freezer.tick(UPDATE_INTERVAL.total_seconds() + 1)
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


@pytest.mark.usefixtures("loaded_entry")
async def test_values(hass: HomeAssistant) -> None:
    """Both sensors show the value of the device with the correct unit."""
    temperature = hass.states.get(TEMPERATURE)
    assert temperature.state == "21.5"
    assert temperature.attributes["unit_of_measurement"] == "°C"
    assert temperature.attributes["device_class"] == "temperature"
    assert temperature.attributes["state_class"] == "measurement"

    humidity = hass.states.get(HUMIDITY)
    assert humidity.state == "48.0"
    assert humidity.attributes["unit_of_measurement"] == "%"
    assert humidity.attributes["device_class"] == "humidity"
    assert humidity.attributes["state_class"] == "measurement"


async def test_registries(hass: HomeAssistant, loaded_entry: MockConfigEntry) -> None:
    """Both sensors have a stable ID and belong to one device."""
    entities = er.async_entries_for_config_entry(
        er.async_get(hass), loaded_entry.entry_id
    )
    assert {entity.unique_id for entity in entities} == {
        "demo-0001_temperature",
        "demo-0001_humidity",
    }
    devices = dr.async_entries_for_config_entry(
        dr.async_get(hass), loaded_entry.entry_id
    )
    assert len(devices) == 1
    assert devices[0].identifiers == {(DOMAIN, "demo-0001")}
    assert devices[0].model == "Climate Sensor with Fan"
    assert devices[0].sw_version == "1.0.0"
    assert {entity.device_id for entity in entities} == {devices[0].id}


@pytest.mark.usefixtures("loaded_entry")
async def test_offline_and_back(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: dict[str, Any],
    freezer: FrozenDateTimeFactory,
) -> None:
    """Values become unavailable and recover with the device."""
    aioclient_mock.clear_requests()
    aioclient_mock.get(STATUS_URL, exc=TimeoutError())
    await _next_update(hass, freezer)
    assert hass.states.get(TEMPERATURE).state == STATE_UNAVAILABLE
    assert hass.states.get(HUMIDITY).state == STATE_UNAVAILABLE

    aioclient_mock.clear_requests()
    aioclient_mock.get(STATUS_URL, json={**status, "temperature": 22.3})
    await _next_update(hass, freezer)
    assert hass.states.get(TEMPERATURE).state == "22.3"
    assert hass.states.get(HUMIDITY).state == "48.0"


@pytest.mark.usefixtures("loaded_entry")
async def test_access_code_becomes_invalid(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Home Assistant asks for a new access code during operation."""
    aioclient_mock.clear_requests()
    aioclient_mock.get(STATUS_URL, status=401)
    await _next_update(hass, freezer)
    assert hass.states.get(TEMPERATURE).state == STATE_UNAVAILABLE
    flows = hass.config_entries.flow.async_progress()
    assert [flow["context"]["source"] for flow in flows] == [SOURCE_REAUTH]
