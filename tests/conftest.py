"""Shared test setup. Example data only."""

from __future__ import annotations

from typing import Any

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.demo_device.const import DOMAIN

STATUS_URL = "http://192.0.2.10:8765/api/status"
USER_INPUT = {"host": "192.0.2.10", "port": 8765, "access_token": "test-code"}


@pytest.fixture(autouse=True)
def _enable_custom_integrations(request: pytest.FixtureRequest) -> None:
    """Let Home Assistant load integrations from custom_components."""
    if "hass" in request.fixturenames:
        request.getfixturevalue("enable_custom_integrations")


@pytest.fixture
def status() -> dict[str, Any]:
    """Return a typical answer of the device."""
    return {
        "device": {
            "id": "demo-0001",
            "name": "Demo Device",
            "model": "Climate Sensor with Fan",
            "firmware": "1.0.0",
        },
        "temperature": 21.5,
        "humidity": 48.0,
        "fan_on": False,
    }


@pytest.fixture
def entry() -> MockConfigEntry:
    """Return an entry like the setup dialog creates it."""
    return MockConfigEntry(
        domain=DOMAIN, title="Demo Device", unique_id="demo-0001", data=USER_INPUT
    )
