"""Simulated climate sensor with a fan, controlled over a local HTTP API.

For development only. Start it with:

    python simulator/demo_device.py

API (every request needs the header "Authorization: Bearer <access code>"):

    GET  /api/status                  read all values
    POST /api/fan     {"on": true}    turn the fan on or off
"""

from __future__ import annotations

import argparse
import hmac
import json
import logging
import math
import os
import time

from aiohttp import web
from aiohttp.typedefs import Handler

# Made-up example values, not real credentials or serial numbers.
DEFAULT_ACCESS_CODE = "demo-1234"
DEVICE_INFO = {
    "id": "demo-0001",
    "name": "Demo Device",
    "model": "Climate Sensor with Fan",
    "firmware": "1.0.0",
}


class DemoDevice:
    """Holds the state of the simulated device."""

    def __init__(self) -> None:
        """Start with the fan turned off."""
        self.fan_on = False

    def status(self) -> dict[str, object]:
        """Return the current values. They drift slowly, like in a real room."""
        wave = math.sin(time.time() / 120)
        return {
            "device": DEVICE_INFO,
            "temperature": round(21.5 + 1.5 * wave, 1),
            "humidity": round(48 - 6 * wave, 1),
            "fan_on": self.fan_on,
        }


DEVICE_KEY = web.AppKey("device", DemoDevice)
ACCESS_CODE_KEY = web.AppKey("access_code", str)


@web.middleware
async def check_access_code(
    request: web.Request, handler: Handler
) -> web.StreamResponse:
    """Reject every request without the correct access code."""
    expected = f"Bearer {request.app[ACCESS_CODE_KEY]}"
    received = request.headers.get("Authorization", "")
    if not hmac.compare_digest(received.encode(), expected.encode()):
        return web.json_response({"error": "invalid_access_code"}, status=401)
    return await handler(request)


async def get_status(request: web.Request) -> web.Response:
    """Handle GET /api/status."""
    return web.json_response(request.app[DEVICE_KEY].status())


async def set_fan(request: web.Request) -> web.Response:
    """Handle POST /api/fan."""
    try:
        data = await request.json()
    except json.JSONDecodeError, UnicodeDecodeError:
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("on"), bool):
        return web.json_response({"error": "expected_on_true_or_false"}, status=400)

    device = request.app[DEVICE_KEY]
    device.fan_on = data["on"]
    return web.json_response(device.status())


def create_app(access_code: str) -> web.Application:
    """Build the web application."""
    app = web.Application(middlewares=[check_access_code])
    app[DEVICE_KEY] = DemoDevice()
    app[ACCESS_CODE_KEY] = access_code
    app.router.add_get("/api/status", get_status)
    app.router.add_post("/api/fan", set_fan)
    return app


def main() -> None:
    """Read the options and start the device."""
    parser = argparse.ArgumentParser(description="Simulated demo device")
    parser.add_argument("--host", default="127.0.0.1", help="default: this PC only")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    access_code = os.environ.get("DEMO_DEVICE_ACCESS_CODE", DEFAULT_ACCESS_CODE)
    if not access_code:
        parser.error("DEMO_DEVICE_ACCESS_CODE must not be empty")

    # Show every request in the terminal. The access code is not logged.
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    web.run_app(create_app(access_code), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
