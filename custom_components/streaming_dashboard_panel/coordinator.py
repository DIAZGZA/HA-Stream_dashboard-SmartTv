"""Coordinador: comprueba de forma centralizada si la TV está accesible."""

from __future__ import annotations

import asyncio
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import (
    CONF_HOST,
    CONF_MAC,
    CONF_PANEL,
    DOMAIN,
    SCAN_INTERVAL,
    WEBOS_PUERTO_WS,
    WEBOS_PUERTO_WSS,
)

_LOGGER = logging.getLogger(__name__)


async def _accesible(host: str, timeout: float = 2.5) -> bool:
    """¿Responde la TV en alguno de los puertos SSAP?"""
    for puerto in (WEBOS_PUERTO_WSS, WEBOS_PUERTO_WS):
        try:
            fut = asyncio.open_connection(host, puerto)
            reader, writer = await asyncio.wait_for(fut, timeout)
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:  # noqa: BLE001
                pass
            return True
        except (OSError, asyncio.TimeoutError):
            continue
    return False


class SdpCoordinator(DataUpdateCoordinator[bool]):
    """Sondea la disponibilidad de la TV."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} {entry.data.get(CONF_HOST)}",
            update_interval=SCAN_INTERVAL,
        )
        self.entry = entry

    @property
    def host(self) -> str:
        return self.entry.data[CONF_HOST]

    @property
    def mac(self) -> str:
        return (self.entry.options.get(CONF_MAC) or self.entry.data.get(CONF_MAC) or "").strip()

    @property
    def panel(self) -> str:
        return self.entry.options.get(CONF_PANEL) or self.entry.data.get(CONF_PANEL) or "/lovelace"

    async def _async_update_data(self) -> bool:
        return await _accesible(self.host)
