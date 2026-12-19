"""Descubrir paneles de Home Assistant y TVs en la red.

No necesita ningún token tuyo de larga duración. Dentro de Home Assistant OS
el Supervisor pone en el entorno del addon la variable `SUPERVISOR_TOKEN`, y
con ella se habla con el núcleo a través del proxy del Supervisor
(`http://supervisor/core`). Fuera de HAOS (modo de prueba) se puede pasar una
`base_url` y un token a mano, pero no es lo normal.
"""

from __future__ import annotations

import json
import os
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

import aiohttp

from . import dlna

SUPERVISOR_CORE = "http://supervisor/core"


# ---------------------------------------------------------------- paneles de HA

def _origen(base_url: str, token_manual: str) -> tuple[str, str]:
    """Devuelve (http_core, token) a usar.

    Con el token del Supervisor se habla por su proxy; si no, con la base_url
    y el token que se pase a mano (solo para pruebas fuera de HAOS).
    """
    sup = os.environ.get("SUPERVISOR_TOKEN")
    if sup and not token_manual:
        return SUPERVISOR_CORE, sup
    if token_manual:
        return base_url.rstrip("/"), token_manual
    if sup:
        return SUPERVISOR_CORE, sup
    raise RuntimeError("no hay token del Supervisor; configura ha_token solo si pruebas fuera de HAOS")


def _url_websocket(http_core: str) -> str:
    """http(s)://.../core  ->  ws(s)://.../core/websocket (o /api/websocket)."""
    p = urlparse(http_core)
    esquema = "wss" if p.scheme == "https" else "ws"
    base = f"{esquema}://{p.netloc}{p.path.rstrip('/')}"
    cola = "/websocket" if base.endswith("/core") else "/api/websocket"
    return base + cola


# Paneles del sistema que no tiene sentido proyectar en la TV.
PANELES_SALTAR = {"config", "developer-tools", "developer_tools", "profile"}


def paneles_de_resultado(panels: dict, incluir_defecto: bool = True) -> list[dict]:
    """De la respuesta de `get_panels` saca [{nombre, ruta}].

    `get_panels` devuelve TODOS los paneles de la barra lateral (Energía, Mapa,
    Registro, Historial y tus dashboards de Lovelace), indexados por url_path.
    """
    out: list[dict] = []
    vistas: set[str] = set()
    for url_path, p in (panels or {}).items():
        if not url_path or url_path in PANELES_SALTAR:
            continue
        titulo = (p.get("title") if isinstance(p, dict) else None) or \
            url_path.replace("-", " ").replace("_", " ").title()
        ruta = "/" + url_path.lstrip("/")
        if ruta not in vistas:
            vistas.add(ruta)
            out.append({"nombre": titulo, "ruta": ruta})
    if incluir_defecto and "/lovelace" not in vistas:
        out.insert(0, {"nombre": "Vista general", "ruta": "/lovelace"})
    out.sort(key=lambda x: x["nombre"].lower())
    return out


async def listar_paneles(base_url: str = "", token_manual: str = "", timeout: float = 8.0) -> list[dict]:
    """Pide a Home Assistant todos los paneles de la barra lateral (get_panels)."""
    http_core, token = _origen(base_url, token_manual)
    ws_url = _url_websocket(http_core)
    async with aiohttp.ClientSession() as sesion:
        async with sesion.ws_connect(ws_url, timeout=aiohttp.ClientTimeout(total=timeout)) as ws:
            await ws.receive_json(timeout=timeout)  # auth_required
            await ws.send_json({"type": "auth", "access_token": token})
            auth = await ws.receive_json(timeout=timeout)
            if auth.get("type") != "auth_ok":
                raise RuntimeError("Home Assistant rechazó el token")
            await ws.send_json({"id": 1, "type": "get_panels"})
            while True:
                msg = await ws.receive_json(timeout=timeout)
                if msg.get("id") == 1 and msg.get("type") == "result":
                    if not msg.get("success", True):
                        raise RuntimeError(msg.get("error", {}).get("message", "error al listar paneles"))
                    return paneles_de_resultado(msg.get("result", {}))


# ---------------------------------------------------------------- TVs en la red

def tv_de_descripcion(xml: str, location: str) -> dict | None:
    """De la descripción UPnP (XML) de un aparato saca {nombre, host}."""
    try:
        raiz = ET.fromstring(xml)
    except ET.ParseError:
        return None
    ns = "{urn:schemas-upnp-org:device-1-0}"
    nombre = None
    for dev in raiz.iter(f"{ns}device"):
        nombre = dev.findtext(f"{ns}friendlyName")
        if nombre:
            break
    host = urlparse(location).hostname
    if not host:
        return None
    return {"nombre": nombre or host, "host": host}


async def descubrir_tvs(timeout: float = 3.0) -> list[dict]:
    """Busca reproductores en la red (SSDP) y devuelve [{nombre, host}]."""
    locations = await dlna.descubrir(timeout=timeout)
    tvs: dict[str, dict] = {}
    async with aiohttp.ClientSession() as sesion:
        for loc in locations:
            try:
                async with sesion.get(loc, timeout=aiohttp.ClientTimeout(total=4)) as r:
                    xml = await r.text()
            except (aiohttp.ClientError, OSError):
                continue
            tv = tv_de_descripcion(xml, loc)
            if tv:
                tvs.setdefault(tv["host"], tv)
    return sorted(tvs.values(), key=lambda t: t["nombre"])
