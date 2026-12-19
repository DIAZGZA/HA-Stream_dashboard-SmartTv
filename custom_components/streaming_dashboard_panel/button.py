"""Botones: proyectar el panel en la TV y apagar la TV."""

from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, entity_platform
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SdpConfigEntry
from .const import (
    CONF_CLIENT_KEY,
    CONF_NAME,
    DOMAIN,
    SERVICE_PROJECT_PANEL,
)
from .coordinator import SdpCoordinator
from .wol import despertar
from .webos import ClienteWebos, WebosError

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: SdpConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([ProyectarButton(coordinator), ApagarButton(coordinator)])

    platform = entity_platform.async_get_current_platform()
    platform.async_register_entity_service(
        SERVICE_PROJECT_PANEL,
        {vol.Required("panel"): cv.string},
        "async_project_panel",
    )


class _SdpBase(CoordinatorEntity[SdpCoordinator], ButtonEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: SdpCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.host)},
            name=coordinator.entry.data.get(CONF_NAME),
            manufacturer="LG",
            model="webOS TV",
        )

    @property
    def available(self) -> bool:
        return bool(self.coordinator.data)

    async def _conectar(self) -> ClienteWebos:
        """Abre el cliente webOS y guarda la clave si la TV devuelve una nueva."""
        entry = self.coordinator.entry
        clave = entry.data.get(CONF_CLIENT_KEY)
        cliente = ClienteWebos(self.coordinator.host, clave)
        nueva = await cliente.conectar()
        if nueva and nueva != clave:
            self.hass.config_entries.async_update_entry(
                entry, data={**entry.data, CONF_CLIENT_KEY: nueva}
            )
        return cliente

    def _url(self, panel: str) -> str:
        if panel.startswith("http://") or panel.startswith("https://"):
            return panel
        try:
            base = get_url(self.hass, allow_internal=True, prefer_external=False)
        except NoURLAvailableError as err:
            raise WebosError("no hay una URL de Home Assistant disponible") from err
        return base.rstrip("/") + "/" + panel.lstrip("/")

    async def _cast(self, panel: str) -> None:
        if self.coordinator.mac:
            try:
                await self.hass.async_add_executor_job(despertar, self.coordinator.mac)
            except Exception as err:  # noqa: BLE001
                _LOGGER.debug("WOL no enviado: %s", err)
        cliente = await self._conectar()
        try:
            await cliente.abrir_navegador(self._url(panel))
        finally:
            await cliente.cerrar()

    async def async_project_panel(self, panel: str) -> None:
        """Servicio de entidad: proyecta un panel concreto."""
        await self._cast(panel)


class ProyectarButton(_SdpBase):
    _attr_translation_key = "project"
    _attr_icon = "mdi:cast-variant"

    def __init__(self, coordinator: SdpCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.host}_project"

    async def async_press(self) -> None:
        await self._cast(self.coordinator.panel)


class ApagarButton(_SdpBase):
    _attr_translation_key = "turn_off"
    _attr_icon = "mdi:television-off"

    def __init__(self, coordinator: SdpCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.host}_turn_off"

    async def async_press(self) -> None:
        cliente = await self._conectar()
        try:
            await cliente.apagar()
        finally:
            await cliente.cerrar()
