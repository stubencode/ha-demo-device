"""Common base for all entities of the demo device."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DemoDeviceCoordinator


class DemoDeviceEntity(CoordinatorEntity[DemoDeviceCoordinator]):
    """An entity that belongs to the demo device."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: DemoDeviceCoordinator, description: EntityDescription
    ) -> None:
        """Set the unique ID and the device information."""
        super().__init__(coordinator)
        self.entity_description = description
        status = coordinator.data
        self._attr_unique_id = f"{status.device_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, status.device_id)},
            name=status.name,
            model=status.model,
            sw_version=status.firmware,
        )
