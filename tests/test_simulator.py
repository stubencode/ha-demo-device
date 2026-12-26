"""Tests for the simulated device. Example data only."""

from __future__ import annotations

from pathlib import Path
import sys

from aiohttp import web
from aiohttp.test_utils import AioHTTPTestCase

sys.path.insert(0, str(Path(__file__).parents[1] / "simulator"))

from demo_device import create_app  # noqa: E402

ACCESS_CODE = "test-code"
HEADERS = {"Authorization": f"Bearer {ACCESS_CODE}"}


class SimulatorTest(AioHTTPTestCase):
    """Test the API of the simulated device."""

    async def get_application(self) -> web.Application:
        """Create a fresh device for every test."""
        return create_app(ACCESS_CODE)

    async def test_status(self) -> None:
        """The status contains plausible values."""
        response = await self.client.get("/api/status", headers=HEADERS)
        self.assertEqual(response.status, 200)
        data = await response.json()
        self.assertEqual(data["device"]["id"], "demo-0001")
        self.assertTrue(20 <= data["temperature"] <= 23)
        self.assertTrue(42 <= data["humidity"] <= 54)
        self.assertIs(data["fan_on"], False)

    async def test_wrong_or_missing_code(self) -> None:
        """Requests without the correct code are rejected."""
        for headers in ({}, {"Authorization": "Bearer wrong"}):
            response = await self.client.get("/api/status", headers=headers)
            self.assertEqual(response.status, 401)
            response = await self.client.post(
                "/api/fan", headers=headers, json={"on": True}
            )
            self.assertEqual(response.status, 401)

        response = await self.client.get("/api/status", headers=HEADERS)
        self.assertIs((await response.json())["fan_on"], False)

    async def test_fan_on_and_off(self) -> None:
        """The fan can be switched and keeps its state."""
        for state in (True, False):
            response = await self.client.post(
                "/api/fan", headers=HEADERS, json={"on": state}
            )
            self.assertEqual(response.status, 200)
            response = await self.client.get("/api/status", headers=HEADERS)
            self.assertIs((await response.json())["fan_on"], state)

    async def test_invalid_fan_request(self) -> None:
        """Invalid input is rejected with a clear error."""
        for body in ("", "no json", "[]", "{}", '{"on": "yes"}', '{"on": 1}'):
            response = await self.client.post("/api/fan", headers=HEADERS, data=body)
            self.assertEqual(response.status, 400, body)
