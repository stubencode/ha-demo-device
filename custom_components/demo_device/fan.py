"""The fan of the demo device."""

from __future__ import annotations

from typing import Any

from homeassistant.components.fan import (
    FanEntity,
    FanEntityDescription,
    FanEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import DemoDeviceAuthError, DemoDeviceConnectionError
from .const import DOMAIN
from .coordinator import DemoDeviceConfigEntry
from .entity import DemoDeviceEntity

# Send only one command at a time to the device.
PARALLEL_UPDATES = 1

FAN = FanEntityDescription(key="fan", translation_key="fan")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DemoDeviceConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create the fan."""
    async_add_entities([DemoDeviceFan(entry.runtime_data, FAN)])


class DemoDeviceFan(DemoDeviceEntity, FanEntity):
    """A fan that can be turned on and off."""

    _attr_supported_features = FanEntityFeature.TURN_ON | FanEntityFeature.TURN_OFF

    @property
    def is_on(self) -> bool:
        """Return whether the fan is running."""
        return self.coordinator.data.fan_on

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Turn the fan on."""
        await self._async_set_fan(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the fan off."""
        await self._async_set_fan(False)

    async def _async_set_fan(self, on: bool) -> None:
        """Send the command and show the new state at once."""
        try:
            status = await self.coordinator.client.async_set_fan(on)
        except DemoDeviceAuthError as err:
            self.coordinator.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="invalid_auth"
            ) from err
        except DemoDeviceConnectionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="cannot_connect"
            ) from err
        self.coordinator.async_set_updated_data(status)
