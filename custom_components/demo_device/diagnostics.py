"""Diagnostics: a file that helps to find problems, without private data."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_HOST
from homeassistant.core import HomeAssistant

from .coordinator import DemoDeviceConfigEntry

TO_REDACT = {CONF_ACCESS_TOKEN, CONF_HOST, "device_id"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: DemoDeviceConfigEntry
) -> dict[str, Any]:
    """Return the diagnostics of the device."""
    coordinator = entry.runtime_data
    return {
        "entry_data": async_redact_data(entry.data, TO_REDACT),
        "last_update_success": coordinator.last_update_success,
        "status": async_redact_data(asdict(coordinator.data), TO_REDACT),
    }
