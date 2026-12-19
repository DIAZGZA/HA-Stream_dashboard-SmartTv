"""Descubrir TVs en la red (SSDP) y listar los paneles de Home Assistant.

Todo asíncrono: ni sockets bloqueantes ni llamadas pesadas en el event loop.
"""

from __future__ import annotations

import asyncio
import socket
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

import aiohttp

from homeassistant.core import HomeAssistant

from .const import SSDP_IP, SSDP_PUERTO, SSDP_RENDERER


def _msearch(target: str, espera: int = 2) -> bytes:
    return (
        "M-SEARCH * HTTP/1.1\r\n"
        f"HOST: {SSDP_IP}:{SSDP_PUERTO}\r\n"
        'MAN: "ssdp:discover"\r\n'
        f"MX: {espera}\r\n"
        f"ST: {target}\r\n\r\n"
    ).encode()


def _header(texto: str, nombre: str) -> str | None:
    for linea in texto.splitlines():
        if ":" in linea and linea.split(":", 1)[0].strip().upper() == nombre.upper():
            return linea.split(":", 1)[1].strip()
    return None


def _nombre_de_xml(xml: str, host: str) -> str:
    try:
        raiz = ET.fromstring(xml)
    except ET.ParseError:
        return host
    ns = "{urn:schemas-upnp-org:device-1-0}"
    for dev in raiz.iter(f"{ns}device"):
        nombre = dev.findtext(f"{ns}friendlyName")
        if nombre:
            return nombre
    return host


async def descubrir_tvs(hass: HomeAssistant, timeout: float = 4.0) -> list[dict]:
    """Devuelve [{nombre, host}] de los reproductores vistos en la red."""
    loop = asyncio.get_running_loop()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    sock.bind(("", 0))
    sock.setblocking(False)
    locations: set[str] = set()
    try:
        sock.sendto(_msearch(SSDP_RENDERER), (SSDP_IP, SSDP_PUERTO))
        fin = loop.time() + timeout
        while loop.time() < fin:
            try:
                datos, _ = await asyncio.wait_for(
                    loop.sock_recvfrom(sock, 2048), fin - loop.time()
                )
            except asyncio.TimeoutError:
                break
            loc = _header(datos.decode("utf-8", "replace"), "LOCATION")
            if loc:
                locations.add(loc)
    finally:
        sock.close()

    tvs: dict[str, dict] = {}
    sesion = aiohttp.ClientSession()
    try:
        for loc in locations:
            host = urlparse(loc).hostname
            if not host:
                continue
            nombre = host
            try:
                async with sesion.get(loc, timeout=aiohttp.ClientTimeout(total=4)) as r:
                    nombre = _nombre_de_xml(await r.text(), host)
            except (aiohttp.ClientError, OSError, asyncio.TimeoutError):
                pass
            tvs.setdefault(host, {"nombre": nombre, "host": host})
    finally:
        await sesion.close()
    return sorted(tvs.values(), key=lambda t: t["nombre"])


# Paneles del sistema que no tiene sentido proyectar en la TV.
_SALTAR = {"config", "developer-tools", "profile", "developer_tools"}


def listar_paneles(hass: HomeAssistant) -> list[dict]:
    """Devuelve [{'value': ruta, 'label': nombre}] con TODOS los paneles de la barra lateral.

    Lee `hass.data['frontend_panels']`, que incluye Energía, Mapa, Registro,
    Historial y tus dashboards de Lovelace. Defensivo con la estructura interna.
    """
    opciones: list[dict] = []
    vistas: set[str] = set()
    paneles = hass.data.get("frontend_panels") or {}
    for url_path, panel in paneles.items():
        if not url_path or url_path in _SALTAR:
            continue
        titulo = getattr(panel, "sidebar_title", None)
        if not titulo and isinstance(panel, dict):
            titulo = panel.get("title")
        if not titulo:
            titulo = url_path.replace("-", " ").replace("_", " ").title()
        ruta = "/" + url_path.lstrip("/")
        if ruta not in vistas:
            vistas.add(ruta)
            opciones.append({"value": ruta, "label": titulo})
    # garantizar el panel por defecto
    if "/lovelace" not in vistas:
        opciones.insert(0, {"value": "/lovelace", "label": "Vista general"})
    opciones.sort(key=lambda o: o["label"].lower())
    return opciones
