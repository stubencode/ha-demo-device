"""The Demo Device integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import DemoDeviceAuthError, DemoDeviceClient, DemoDeviceConnectionError
from .const import DOMAIN

type DemoDeviceConfigEntry = ConfigEntry[DemoDeviceClient]


async def async_setup_entry(hass: HomeAssistant, entry: DemoDeviceConfigEntry) -> bool:
    """Connect to the device when Home Assistant starts."""
    client = DemoDeviceClient(
        async_get_clientsession(hass),
        entry.data[CONF_HOST],
        entry.data[CONF_PORT],
        entry.data[CONF_ACCESS_TOKEN],
    )
    try:
        await client.async_get_status()
    except DemoDeviceAuthError as err:
        raise ConfigEntryAuthFailed(
            translation_domain=DOMAIN, translation_key="invalid_auth"
        ) from err
    except DemoDeviceConnectionError as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN, translation_key="cannot_connect"
        ) from err

    entry.runtime_data = client
    return True


async def async_unload_entry(hass: HomeAssistant, entry: DemoDeviceConfigEntry) -> bool:
    """Unload the integration."""
    return True
