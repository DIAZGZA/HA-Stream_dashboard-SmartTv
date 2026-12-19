"""Sensor binario: si la TV está accesible en la red."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SdpConfigEntry
from .const import CONF_NAME, DOMAIN
from .coordinator import SdpCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: SdpConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([AccesibleSensor(entry.runtime_data)])


class AccesibleSensor(CoordinatorEntity[SdpCoordinator], BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "reachable"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator: SdpCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.host}_reachable"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.host)},
            name=coordinator.entry.data.get(CONF_NAME),
            manufacturer="LG",
            model="webOS TV",
        )

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data)
