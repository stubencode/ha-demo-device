"""Client for the local HTTP API of the demo device.

This module knows nothing about Home Assistant, so it can become its own
library later.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout
from yarl import URL

REQUEST_TIMEOUT = ClientTimeout(total=10)


class DemoDeviceError(Exception):
    """Base error of the demo device client."""


class DemoDeviceConnectionError(DemoDeviceError):
    """The device cannot be reached or sends an unexpected answer."""


class DemoDeviceAuthError(DemoDeviceError):
    """The device rejected the access code."""


@dataclass(frozen=True, slots=True)
class DemoDeviceStatus:
    """The current values of the device."""

    device_id: str
    name: str
    model: str
    firmware: str
    temperature: float
    humidity: float
    fan_on: bool

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> DemoDeviceStatus:
        """Create the status from the answer of the device."""
        device = data["device"]
        return cls(
            device_id=str(device["id"]),
            name=str(device["name"]),
            model=str(device["model"]),
            firmware=str(device["firmware"]),
            temperature=float(data["temperature"]),
            humidity=float(data["humidity"]),
            fan_on=bool(data["fan_on"]),
        )


class DemoDeviceClient:
    """Talks to one demo device."""

    def __init__(
        self, session: ClientSession, host: str, port: int, access_code: str
    ) -> None:
        """Prepare the client. Raises ValueError if the host is not valid."""
        self._session = session
        self._base_url = URL.build(scheme="http", host=host, port=port)
        self._headers = {"Authorization": f"Bearer {access_code}"}

    async def async_get_status(self) -> DemoDeviceStatus:
        """Read all values from the device."""
        return await self._async_request("GET", "status")

    async def async_set_fan(self, on: bool) -> DemoDeviceStatus:
        """Turn the fan on or off and return the new values."""
        return await self._async_request("POST", "fan", {"on": on})

    async def _async_request(
        self, method: str, endpoint: str, body: dict[str, Any] | None = None
    ) -> DemoDeviceStatus:
        """Send a request. The device always answers with its status."""
        try:
            async with self._session.request(
                method,
                self._base_url / "api" / endpoint,
                json=body,
                headers=self._headers,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
            ) as response:
                if response.status in (401, 403):
                    raise DemoDeviceAuthError("Access code rejected")
                if response.status != 200:
                    raise DemoDeviceConnectionError(
                        f"Unexpected HTTP status {response.status}"
                    )
                return DemoDeviceStatus.from_api(await response.json())
        except (TimeoutError, ClientError) as err:
            raise DemoDeviceConnectionError("Device not reachable") from err
        except (KeyError, TypeError, ValueError) as err:
            raise DemoDeviceConnectionError("Unexpected answer") from err
