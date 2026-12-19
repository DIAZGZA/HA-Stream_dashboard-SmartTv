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


def paneles_de_resultado(dashboards: list[dict], incluir_defecto: bool = True) -> list[dict]:
    """De la respuesta de `lovelace/dashboards/list` saca [{nombre, ruta}].

    El panel por defecto (Vista general) no aparece en esa lista, así que se
    añade a mano salvo que ya exista uno con esa ruta.
    """
    out: list[dict] = []
    if incluir_defecto:
        out.append({"nombre": "Vista general", "ruta": "/lovelace"})
    for d in dashboards or []:
        url = d.get("url_path")
        if not url:
            continue
        out.append({"nombre": d.get("title") or url, "ruta": "/" + url.lstrip("/")})
    vistas: set[str] = set()
    unicas: list[dict] = []
    for p in out:
        if p["ruta"] not in vistas:
            vistas.add(p["ruta"])
            unicas.append(p)
    return unicas


async def listar_paneles(base_url: str = "", token_manual: str = "", timeout: float = 8.0) -> list[dict]:
    """Pide a Home Assistant la lista de dashboards de Lovelace."""
    http_core, token = _origen(base_url, token_manual)
    ws_url = _url_websocket(http_core)
    async with aiohttp.ClientSession() as sesion:
        async with sesion.ws_connect(ws_url, timeout=aiohttp.ClientTimeout(total=timeout)) as ws:
            await ws.receive_json(timeout=timeout)  # auth_required
            await ws.send_json({"type": "auth", "access_token": token})
            auth = await ws.receive_json(timeout=timeout)
            if auth.get("type") != "auth_ok":
                raise RuntimeError("Home Assistant rechazó el token")
            await ws.send_json({"id": 1, "type": "lovelace/dashboards/list"})
            while True:
                msg = await ws.receive_json(timeout=timeout)
                if msg.get("id") == 1 and msg.get("type") == "result":
                    if not msg.get("success", True):
                        raise RuntimeError(msg.get("error", {}).get("message", "error al listar dashboards"))
                    return paneles_de_resultado(msg.get("result", []))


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
