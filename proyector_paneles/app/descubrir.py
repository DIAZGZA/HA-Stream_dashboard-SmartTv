"""Descubrir paneles de Home Assistant y TVs en la red.

No necesita ningún token tuyo de larga duración. Dentro de Home Assistant OS
el Supervisor pone en el entorno del addon la variable `SUPERVISOR_TOKEN`, y
con ella se habla con el núcleo a través del proxy del Supervisor
(`http://supervisor/core`). Fuera de HAOS (modo de prueba) se puede pasar una
`base_url` y un token a mano, pero no es lo normal.
"""

from __future__ import annotations

import asyncio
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


def _origenes(base_url: str, token_manual: str) -> list[tuple[str, str, str]]:
    """Orígenes (ws_url, token, etiqueta) a probar, EN ORDEN.

    Dentro de HAOS lo normal y fiable es el proxy del Supervisor, así que va
    PRIMERO aunque se haya rellenado `ha_token`. La conexión directa con
    `base_url` + `ha_token` queda como plan B (p. ej. pruebas fuera de HAOS).
    """
    res: list[tuple[str, str, str]] = []
    sup = os.environ.get("SUPERVISOR_TOKEN")
    if sup:
        res.append((_url_websocket(SUPERVISOR_CORE), sup, "proxy del Supervisor"))
    if base_url and token_manual:
        res.append((_url_websocket(base_url.rstrip("/")), token_manual, "conexión directa"))
    return res


class _FalloWS(Exception):
    """Fallo en el websocket, con la etapa en que ocurrió."""

    def __init__(self, etapa: str, causa: object):
        super().__init__(f"{etapa} ({causa})")
        self.etapa = etapa


async def _pedir(ws_url: str, token: str, timeout: float, tipo: str):
    """Conecta, autentica en banda y manda un comando; devuelve msg['result']."""
    async with aiohttp.ClientSession() as sesion:
        try:
            ws = await sesion.ws_connect(ws_url, timeout=aiohttp.ClientTimeout(total=timeout))
        except Exception as e:  # noqa: BLE001
            raise _FalloWS("al conectar", e) from e
        try:
            try:
                await ws.receive_json(timeout=timeout)  # auth_required
            except Exception as e:  # noqa: BLE001
                raise _FalloWS("esperando la autenticación (el núcleo cortó la conexión)", e) from e
            await ws.send_json({"type": "auth", "access_token": token})
            try:
                auth = await ws.receive_json(timeout=timeout)
            except Exception as e:  # noqa: BLE001
                raise _FalloWS("durante la autenticación", e) from e
            if auth.get("type") != "auth_ok":
                raise _FalloWS("token rechazado", auth.get("message") or auth.get("type"))
            await ws.send_json({"id": 1, "type": tipo})
            while True:
                try:
                    msg = await ws.receive_json(timeout=timeout)
                except Exception as e:  # noqa: BLE001
                    raise _FalloWS("esperando la respuesta (el núcleo cortó tras autenticar)", e) from e
                if msg.get("id") == 1 and msg.get("type") == "result":
                    if not msg.get("success", True):
                        raise _FalloWS("en la respuesta", msg.get("error", {}).get("message"))
                    return msg.get("result")
        finally:
            await ws.close()


async def _pedir_paneles(ws_url: str, token: str, timeout: float) -> list[dict]:
    """Un intento: conecta, autentica en banda y pide `get_panels`."""
    return paneles_de_resultado(await _pedir(ws_url, token, timeout, "get_panels") or {})


async def listar_paneles(base_url: str = "", token_manual: str = "", timeout: float = 8.0,
                         intentos: int = 6) -> list[dict]:
    """Pide a Home Assistant todos los paneles de la barra lateral (get_panels).

    Prueba primero el proxy del Supervisor y, si falla, la conexión directa.
    Reintenta en cada origen con espera creciente (hasta ~25 s en total): justo
    tras reconstruir o reiniciar, el núcleo de Home Assistant tarda un rato en
    estar listo y la conexión se corta («Server disconnected») hasta que arranca
    del todo.
    """
    origenes = _origenes(base_url, token_manual)
    if not origenes:
        raise RuntimeError(
            "No hay forma de conectar: no se encontró el token del Supervisor "
            "(¿`run.sh` sin `with-contenv`?) y no se indicó base_url + ha_token."
        )
    ultimo: tuple[str, _FalloWS] | None = None
    for ws_url, token, etiqueta in origenes:
        for intento in range(max(1, intentos)):
            try:
                return await _pedir_paneles(ws_url, token, timeout)
            except _FalloWS as e:
                ultimo = (etiqueta, e)
                if e.etapa == "token rechazado":
                    break  # reintentar no ayuda; pasa al siguiente origen
                if intento < intentos - 1:
                    await asyncio.sleep(min(2 + intento, 6))  # espera creciente
    etq, err = ultimo  # type: ignore[misc]
    raise RuntimeError(
        f"No se pudieron listar los paneles (vía {etq}): {err}. Si acabas de "
        "reconstruir o reiniciar, espera a que Home Assistant termine de arrancar "
        "y vuelve a pulsar «Buscar paneles»."
    )


async def url_base_de_ha(base_url: str = "", token_manual: str = "", timeout: float = 8.0,
                         intentos: int = 4) -> str:
    """Devuelve la URL con la que la TV puede abrir Home Assistant.

    Si `base_url` está puesto, se usa tal cual (lo que el usuario quiera que abra
    la TV). Si está vacío, se le pregunta a Home Assistant su propia dirección
    (`get_config` → `internal_url` y, si no, `external_url`).
    """
    if (base_url or "").strip():
        return base_url.strip().rstrip("/")
    origenes = _origenes(base_url, token_manual)
    if not origenes:
        raise RuntimeError(
            "No sé la dirección de Home Assistant. Pon «base_url» en la "
            "configuración del complemento (p. ej. http://homeassistantpi:8123)."
        )
    ultimo: tuple[str, _FalloWS] | None = None
    for ws_url, token, etiqueta in origenes:
        for intento in range(max(1, intentos)):
            try:
                cfg = await _pedir(ws_url, token, timeout, "get_config") or {}
                url = (cfg.get("internal_url") or cfg.get("external_url") or "").rstrip("/")
                if url:
                    return url
                raise _FalloWS("sin URL en la configuración",
                               "internal_url/external_url vacíos en Home Assistant")
            except _FalloWS as e:
                ultimo = (etiqueta, e)
                if e.etapa in ("token rechazado", "sin URL en la configuración"):
                    break
                if intento < intentos - 1:
                    await asyncio.sleep(min(2 + intento, 6))
    etq, err = ultimo  # type: ignore[misc]
    raise RuntimeError(
        f"No pude obtener la dirección de Home Assistant (vía {etq}): {err}. "
        "Pon «base_url» en la configuración del complemento con la dirección de "
        "tu Home Assistant (p. ej. http://homeassistantpi:8123)."
    )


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
