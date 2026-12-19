"""Ruta A: hablar con la TV LG por su protocolo SSAP para abrir el navegador.

SSAP es el protocolo que usa el propio mando-app de LG. Se conecta por
websocket, la TV pide permiso en pantalla la primera vez y devuelve una
«client-key» que se guarda para no volver a pedirlo.
"""

from __future__ import annotations

import asyncio
import json
import ssl
from typing import Any

import aiohttp

from .const import (
    WEBOS_APP_NAVEGADOR,
    WEBOS_MANIFIESTO,
    WEBOS_PUERTO_WS,
    WEBOS_PUERTO_WSS,
)


class WebosError(Exception):
    """No se pudo hablar con la TV por SSAP."""


class EmparejamientoRechazado(WebosError):
    """La TV no aceptó el permiso (nadie pulsó «Sí» en pantalla)."""


def mensaje_registro(client_key: str | None) -> dict[str, Any]:
    """Primer mensaje: pide permiso, o reutiliza la clave si ya la hay."""
    payload = dict(WEBOS_MANIFIESTO)
    if client_key:
        payload = {**payload, "client-key": client_key}
    return {"type": "register", "id": "registro", "payload": payload}


def mensaje_peticion(id_: str, uri: str, payload: dict | None = None) -> dict[str, Any]:
    msg: dict[str, Any] = {"type": "request", "id": id_, "uri": uri}
    if payload is not None:
        msg["payload"] = payload
    return msg


def mensaje_abrir_navegador(id_: str, url: str) -> dict[str, Any]:
    return mensaje_peticion(
        id_,
        "ssap://system.launcher/launch",
        {"id": WEBOS_APP_NAVEGADOR, "params": {"target": url}},
    )


class ClienteWebos:
    def __init__(self, host: str, client_key: str | None = None, timeout: float = 8.0):
        self.host = host
        self.client_key = client_key
        self.timeout = timeout
        self._sesion: aiohttp.ClientSession | None = None
        self._ws: aiohttp.ClientWebSocketResponse | None = None
        self._n = 0

    def _id(self) -> str:
        self._n += 1
        return f"p{self._n}"

    async def __aenter__(self) -> "ClienteWebos":
        await self.conectar()
        return self

    async def __aexit__(self, *_exc) -> None:
        await self.cerrar()

    async def conectar(self) -> str | None:
        """Abre el websocket y se registra. Devuelve la client-key (nueva o la de antes)."""
        self._sesion = aiohttp.ClientSession()
        try:
            sin_verificar = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            sin_verificar.check_hostname = False
            sin_verificar.verify_mode = ssl.CERT_NONE
            intentos = [
                (f"wss://{self.host}:{WEBOS_PUERTO_WSS}", sin_verificar),
                (f"ws://{self.host}:{WEBOS_PUERTO_WS}", None),
            ]
            ultimo: Exception | None = None
            for url, ctx in intentos:
                try:
                    self._ws = await asyncio.wait_for(
                        self._sesion.ws_connect(url, ssl=ctx, heartbeat=30), self.timeout
                    )
                except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as err:
                    ultimo = err
                    continue
                return await self._registrar()
            raise WebosError(f"no se pudo conectar con la TV {self.host}: {ultimo}")
        except BaseException:
            # pase lo que pase (incluido emparejamiento rechazado), no dejar
            # la sesión aiohttp abierta («Unclosed client session»).
            await self.cerrar()
            raise

    async def _registrar(self) -> str | None:
        try:
            return await self._intento_registro(self.client_key)
        except EmparejamientoRechazado:
            # La clave guardada puede haber dejado de valer (p. ej. tras cambiar
            # el manifiesto). Se descarta y se reintenta de cero para que la TV
            # vuelva a mostrar el aviso de permiso.
            if self.client_key:
                self.client_key = None
                return await self._intento_registro(None)
            raise

    async def _intento_registro(self, client_key: str | None) -> str | None:
        assert self._ws is not None
        await self._ws.send_json(mensaje_registro(client_key))
        # La TV responde con "registered" (ya aceptada) o pide PROMPT y luego registered.
        fin = asyncio.get_running_loop().time() + 40  # el usuario tiene que pulsar "Sí"
        while asyncio.get_running_loop().time() < fin:
            resp = await self._recibir(timeout=fin - asyncio.get_running_loop().time())
            tipo = resp.get("type")
            if tipo == "registered":
                self.client_key = resp.get("payload", {}).get("client-key", client_key)
                return self.client_key
            if tipo == "error":
                raise EmparejamientoRechazado(resp.get("error", "rechazado"))
            # "response" con pairingType PROMPT: seguir esperando el "registered"
        raise EmparejamientoRechazado("la TV no confirmó el permiso a tiempo")

    async def _recibir(self, timeout: float) -> dict[str, Any]:
        assert self._ws is not None
        msg = await asyncio.wait_for(self._ws.receive(), max(timeout, 0.1))
        if msg.type in (aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
            raise WebosError("la TV cerró la conexión")
        return json.loads(msg.data)

    async def _pedir(self, mensaje: dict[str, Any]) -> dict[str, Any]:
        assert self._ws is not None
        await self._ws.send_json(mensaje)
        fin = asyncio.get_running_loop().time() + self.timeout
        while asyncio.get_running_loop().time() < fin:
            resp = await self._recibir(timeout=fin - asyncio.get_running_loop().time())
            if resp.get("id") == mensaje["id"]:
                if resp.get("type") == "error" or resp.get("payload", {}).get("returnValue") is False:
                    raise WebosError(resp.get("error") or resp.get("payload"))
                return resp
        raise WebosError("la TV no contestó a la orden")

    async def abrir_navegador(self, url: str) -> None:
        await self._pedir(mensaje_abrir_navegador(self._id(), url))

    async def apagar(self) -> None:
        await self._pedir(mensaje_peticion(self._id(), "ssap://system/turnOff"))

    async def cerrar(self) -> None:
        if self._ws is not None and not self._ws.closed:
            await self._ws.close()
        if self._sesion is not None and not self._sesion.closed:
            await self._sesion.close()
        self._ws = self._sesion = None
