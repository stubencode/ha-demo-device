"""Config flow: the setup dialog of the Demo Device integration."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_HOST, CONF_PORT
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import probatio

from .api import (
    DemoDeviceAuthError,
    DemoDeviceClient,
    DemoDeviceConnectionError,
    DemoDeviceStatus,
)
from .const import DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)

ACCESS_CODE_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))

USER_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_HOST): str,
        probatio.Required(CONF_PORT, default=DEFAULT_PORT): cv.port,
        probatio.Required(probatio.Secret(CONF_ACCESS_TOKEN)): ACCESS_CODE_SELECTOR,
    }
)

REAUTH_SCHEMA = probatio.Schema(
    {probatio.Required(probatio.Secret(CONF_ACCESS_TOKEN)): ACCESS_CODE_SELECTOR}
)


class DemoDeviceConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the setup dialog."""

    async def _async_try_connect(
        self, data: Mapping[str, Any], errors: dict[str, str]
    ) -> DemoDeviceStatus | None:
        """Read the status, or fill in errors if that does not work."""
        try:
            client = DemoDeviceClient(
                async_get_clientsession(self.hass),
                data[CONF_HOST],
                data[CONF_PORT],
                data[CONF_ACCESS_TOKEN],
            )
        except ValueError:
            errors[CONF_HOST] = "invalid_host"
            return None

        try:
            return await client.async_get_status()
        except DemoDeviceAuthError:
            errors["base"] = "invalid_auth"
        except DemoDeviceConnectionError:
            errors["base"] = "cannot_connect"
        except Exception:
            _LOGGER.exception("Unexpected error while connecting")
            errors["base"] = "unknown"
        return None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for host, port and access code."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = {**user_input, CONF_HOST: user_input[CONF_HOST].strip()}
            if status := await self._async_try_connect(user_input, errors):
                await self.async_set_unique_id(status.device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=status.name, data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start when the device no longer accepts the access code."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the new access code."""
        errors: dict[str, str] = {}
        if user_input is not None:
            entry = self._get_reauth_entry()
            if status := await self._async_try_connect(
                {**entry.data, **user_input}, errors
            ):
                await self.async_set_unique_id(status.device_id)
                self._abort_if_unique_id_mismatch(reason="wrong_device")
                return self.async_update_reload_and_abort(
                    entry, data_updates=user_input
                )

        return self.async_show_form(
            step_id="reauth_confirm", data_schema=REAUTH_SCHEMA, errors=errors
        )
