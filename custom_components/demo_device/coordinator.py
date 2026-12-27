"""Coordinator: reads all values of the demo device in one request."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    DemoDeviceAuthError,
    DemoDeviceClient,
    DemoDeviceConnectionError,
    DemoDeviceStatus,
)
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

UPDATE_INTERVAL = timedelta(seconds=30)

type DemoDeviceConfigEntry = ConfigEntry[DemoDeviceCoordinator]


class DemoDeviceCoordinator(DataUpdateCoordinator[DemoDeviceStatus]):
    """Fetch the status regularly and share it with all entities."""

    config_entry: DemoDeviceConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: DemoDeviceConfigEntry,
        client: DemoDeviceClient,
    ) -> None:
        """Prepare the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
            always_update=False,
        )
        self.client = client

    async def _async_update_data(self) -> DemoDeviceStatus:
        """Read the current values from the device."""
        try:
            return await self.client.async_get_status()
        except DemoDeviceAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="invalid_auth"
            ) from err
        except DemoDeviceConnectionError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN, translation_key="cannot_connect"
            ) from err
