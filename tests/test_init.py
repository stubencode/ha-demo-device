"""Tests for starting and stopping the integration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from .conftest import STATUS_URL

TRANSLATIONS = Path(__file__).parents[1] / "custom_components/demo_device/translations"


async def test_load_and_unload(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: dict[str, Any],
    entry: MockConfigEntry,
) -> None:
    """The integration starts and stops cleanly."""
    aioclient_mock.get(STATUS_URL, json=status)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_device_not_reachable(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    """Home Assistant tries again later if the device is offline."""
    aioclient_mock.get(STATUS_URL, exc=TimeoutError())
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_access_code_rejected(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    """Home Assistant asks for a new access code."""
    aioclient_mock.get(STATUS_URL, status=401)
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert [flow["context"]["source"] for flow in flows] == [SOURCE_REAUTH]


def _keys(data: dict[str, Any], prefix: str = "") -> set[str]:
    """Return all keys of a nested dictionary."""
    keys: set[str] = set()
    for key, value in data.items():
        keys |= (
            _keys(value, f"{prefix}{key}.")
            if isinstance(value, dict)
            else {prefix + key}
        )
    return keys


def test_translations_are_complete() -> None:
    """English and German contain the same texts."""
    english = json.loads((TRANSLATIONS / "en.json").read_text(encoding="utf-8"))
    german = json.loads((TRANSLATIONS / "de.json").read_text(encoding="utf-8"))
    assert _keys(english) == _keys(german)
