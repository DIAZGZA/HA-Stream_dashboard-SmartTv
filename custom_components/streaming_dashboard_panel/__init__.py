"""Integración Streaming dashboard panel: proyecta un panel de HA en una TV LG (webOS)."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import PLATFORMS
from .coordinator import SdpCoordinator

type SdpConfigEntry = ConfigEntry[SdpCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: SdpConfigEntry) -> bool:
    """Configura una TV a partir de su entrada."""
    coordinator = SdpCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_actualizar))
    return True


async def _actualizar(hass: HomeAssistant, entry: SdpConfigEntry) -> None:
    """Recarga la entrada al cambiar las opciones."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: SdpConfigEntry) -> bool:
    """Descarga la entrada."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
