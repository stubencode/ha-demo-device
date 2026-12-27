"""Tests for the diagnostics."""

from __future__ import annotations

import json

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.demo_device.diagnostics import async_get_config_entry_diagnostics


async def test_no_private_data(
    hass: HomeAssistant, loaded_entry: MockConfigEntry
) -> None:
    """Values are included, but no access code, address or serial number."""
    data = await async_get_config_entry_diagnostics(hass, loaded_entry)
    assert data["last_update_success"] is True
    assert data["status"]["temperature"] == 21.5
    assert data["entry_data"]["port"] == 8765

    text = json.dumps(data)
    for private in ("test-code", "192.0.2.10", "demo-0001"):
        assert private not in text
