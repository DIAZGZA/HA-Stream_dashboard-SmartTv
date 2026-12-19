"""Descubre paneles de Home Assistant y TVs compatibles en la red."""

from __future__ import annotations

import asyncio
import json
import re
from urllib.parse import urlparse

import aiohttp

from . import dlna
from .const import RENDERER, SSDP_IP, SSDP_PUERTO


def _ws_url(base: str) -> str:
    return base.replace("http://", "ws://").replace("https://", "wss://") + "/api/websocket"


async def listar_paneles(base_url: str, token: str) -> list[dict]:
    """Devuelve los dashboards de HA como [{nombre, ruta}]."""
    async with aiohttp.ClientSession() as sesion:
        async with sesion.ws_connect(_ws_url(base_url), heartbeat=30) as ws:
            await ws.receive()  # auth_required
            await ws.send_json({"type": "auth", "access_token": token})
            resp = await ws.receive_json()
            if resp.get("type") != "auth_ok":
                raise RuntimeError(f"HA rechazó el token: {resp}")
            await ws.send_json({"id": 1, "type": "lovelace/dashboards/list"})
            while True:
                resp = await ws.receive_json()
                if resp.get("id") == 1:
                    if not resp.get("success"):
                        raise RuntimeError(resp.get("error"))
                    dashboards = resp["result"]
                    break
    return [
        {"nombre": d.get("title") or d["url_path"], "ruta": "/" + d["url_path"]}
        for d in dashboards
    ]


def _nombre_desde_xml(xml: str) -> str | None:
    m = re.search(r"<friendlyName>(.*?)</friendlyName>", xml)
    return m.group(1) if m else None


async def descubrir_tvs(timeout: float = 3.0) -> list[dict]:
    """Busca reproductores DLNA y devuelve [{nombre, host}]."""
    locations = await dlna.descubrir(timeout=timeout)
    vistos: dict[str, str] = {}
    async with aiohttp.ClientSession() as sesion:
        for loc in locations:
            host = urlparse(loc).hostname or ""
            try:
                async with sesion.get(loc, timeout=aiohttp.ClientTimeout(total=3)) as r:
                    xml = await r.text()
                nombre = _nombre_desde_xml(xml) or host
            except Exception:  # noqa: BLE001
                nombre = host
            vistos[host] = nombre
    return [{"nombre": n, "host": h} for h, n in sorted(vistos.items(), key=lambda x: x[1])]