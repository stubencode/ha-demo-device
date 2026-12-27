"""Temperature and humidity of the demo device."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import DemoDeviceStatus
from .coordinator import DemoDeviceConfigEntry
from .entity import DemoDeviceEntity

# The coordinator already fetches all values in one request.
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class DemoDeviceSensorDescription(SensorEntityDescription):
    """Describes a sensor and where its value comes from."""

    value_fn: Callable[[DemoDeviceStatus], float]


# Home Assistant translates the names itself, based on the device class.
SENSORS = (
    DemoDeviceSensorDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        value_fn=lambda status: status.temperature,
    ),
    DemoDeviceSensorDescription(
        key="humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda status: status.humidity,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DemoDeviceConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create the sensors."""
    async_add_entities(
        DemoDeviceSensor(entry.runtime_data, description) for description in SENSORS
    )


class DemoDeviceSensor(DemoDeviceEntity, SensorEntity):
    """A measured value of the demo device."""

    entity_description: DemoDeviceSensorDescription

    @property
    def native_value(self) -> float:
        """Return the current value."""
        return self.entity_description.value_fn(self.coordinator.data)
