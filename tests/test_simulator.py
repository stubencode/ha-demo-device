"""Tests for the simulated device. Example data only."""

from __future__ import annotations

from collections.abc import AsyncGenerator

from aiohttp.test_utils import TestClient, TestServer
import pytest

from custom_components.demo_device.api import DemoDeviceAuthError, DemoDeviceClient
from simulator.demo_device import create_app

ACCESS_CODE = "test-code"
HEADERS = {"Authorization": f"Bearer {ACCESS_CODE}"}


@pytest.fixture
async def device(socket_enabled: None) -> AsyncGenerator[TestClient]:
    """Start a fresh device on this PC for every test."""
    async with TestClient(TestServer(create_app(ACCESS_CODE))) as client:
        yield client


async def test_status(device: TestClient) -> None:
    """The status contains plausible values."""
    response = await device.get("/api/status", headers=HEADERS)
    assert response.status == 200
    data = await response.json()
    assert data["device"]["id"] == "demo-0001"
    assert 20 <= data["temperature"] <= 23
    assert 42 <= data["humidity"] <= 54
    assert data["fan_on"] is False


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}])
async def test_wrong_or_missing_code(
    device: TestClient, headers: dict[str, str]
) -> None:
    """Requests without the correct code are rejected and change nothing."""
    response = await device.get("/api/status", headers=headers)
    assert response.status == 401
    response = await device.post("/api/fan", headers=headers, json={"on": True})
    assert response.status == 401

    response = await device.get("/api/status", headers=HEADERS)
    assert (await response.json())["fan_on"] is False


async def test_fan_on_and_off(device: TestClient) -> None:
    """The fan can be switched and keeps its state."""
    for state in (True, False):
        response = await device.post("/api/fan", headers=HEADERS, json={"on": state})
        assert response.status == 200
        response = await device.get("/api/status", headers=HEADERS)
        assert (await response.json())["fan_on"] is state


@pytest.mark.parametrize(
    "body", ["", "no json", "[]", "{}", '{"on": "yes"}', '{"on": 1}']
)
async def test_invalid_fan_request(device: TestClient, body: str) -> None:
    """Invalid input is rejected with a clear error."""
    response = await device.post("/api/fan", headers=HEADERS, data=body)
    assert response.status == 400


async def test_client_and_device_fit_together(device: TestClient) -> None:
    """The client of the integration understands the simulated device."""
    host, port = device.host, device.port
    client = DemoDeviceClient(device.session, host, port, ACCESS_CODE)
    status = await client.async_get_status()
    assert status.device_id == "demo-0001"
    assert status.fan_on is False
    assert (await client.async_set_fan(True)).fan_on is True
    assert (await client.async_get_status()).fan_on is True

    client = DemoDeviceClient(device.session, host, port, "wrong")
    with pytest.raises(DemoDeviceAuthError):
        await client.async_get_status()
