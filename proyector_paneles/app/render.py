"""Ruta B: dibuja el panel con un navegador oculto y lo convierte en vídeo HLS.

Monta una pantalla virtual (Xvfb), abre Chromium a pantalla completa con la
URL del panel y graba esa pantalla con ffmpeg en trozos HLS que luego sirve el
servidor del addon. Es la vía para TVs cuyo navegador es demasiado viejo para
el frontend de Home Assistant (p. ej. LG webOS): la TV solo reproduce vídeo.

Como el Chromium del servidor abre Home Assistant «desde cero», se encontraría
la pantalla de login. Para evitarlo, si hay un `ha_token` (token de larga
duración), se inyecta la sesión en el almacenamiento local del navegador por
CDP (puerto de depuración) antes de cargar el panel; así graba el panel y no
el login, sin tocar la configuración de Home Assistant.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import shutil
import time
from pathlib import Path
from urllib.parse import urlparse

import aiohttp

_LOG = logging.getLogger("proyector")

# 10 años: un token de larga duración no caduca pronto, así el frontend no
# intenta refrescar ni manda al login durante el uso como panel.
_DIEZ_ANOS = 10 * 365 * 24 * 3600


class RenderError(Exception):
    pass


def _chromium_bin() -> str | None:
    """Alpine instala el binario como 'chromium' o 'chromium-browser'."""
    for nombre in ("chromium", "chromium-browser"):
        if shutil.which(nombre):
            return nombre
    return None


def _origen(url: str) -> str:
    """Esquema + host(+puerto) de una URL, sin ruta: el origen para localStorage."""
    p = urlparse(url)
    return f"{p.scheme}://{p.netloc}"


def _hass_tokens(origen: str, token: str) -> str:
    """Estructura `hassTokens` que el frontend de HA guarda en localStorage."""
    ahora_ms = int(time.time() * 1000)
    datos = {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": _DIEZ_ANOS,
        "hassUrl": origen,
        "clientId": None,
        "expires": ahora_ms + _DIEZ_ANOS * 1000,
        "refresh_token": "",
    }
    return json.dumps(datos)


class RenderHLS:
    def __init__(self, url: str, salida: Path, base: str = "", token: str = "",
                 ancho: int = 1920, alto: int = 1080, fps: int = 15,
                 display: str = ":99", cdp_port: int = 9333):
        self.url = url
        self.salida = salida
        self.base = (base or _origen(url)).rstrip("/")
        self.token = token or ""
        self.ancho, self.alto, self.fps = ancho, alto, fps
        self.display = display
        self.cdp_port = cdp_port
        self._procs: list[asyncio.subprocess.Process] = []

    def _falta(self) -> list[str]:
        falta = ["Xvfb"] if shutil.which("Xvfb") is None else []
        if _chromium_bin() is None:
            falta.append("chromium")
        if shutil.which("ffmpeg") is None:
            falta.append("ffmpeg")
        return falta

    async def _comprobar_alcance(self) -> None:
        """Falla pronto y claro si la URL base no responde (p. ej. puerto mal:
        con HTTPS tras un proxy suele ser sin «:8123», p. ej. https://tu-dominio)."""
        origen = _origen(self.url)
        try:
            async with aiohttp.ClientSession() as s:
                async with s.get(origen, timeout=aiohttp.ClientTimeout(total=8),
                                 ssl=False) as r:
                    await r.read()
        except Exception as err:  # noqa: BLE001
            raise RenderError(
                f"La URL base no responde: {origen} — comprueba «base_url» en la "
                f"configuración (si usas HTTPS por un proxy, normalmente va SIN "
                f"«:8123», p. ej. https://tu-dominio). Detalle: {err}"
            ) from err

    async def _lanzar(self, *args: str, entorno: dict | None = None) -> asyncio.subprocess.Process:
        p = await asyncio.create_subprocess_exec(
            *args, env=entorno, stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        self._procs.append(p)
        return p

    async def _inyectar_sesion(self) -> None:
        """Inyecta la sesión de HA en el Chromium por CDP, para no ver el login."""
        base_cdp = f"http://127.0.0.1:{self.cdp_port}"
        async with aiohttp.ClientSession() as s:
            objetivo = None
            for _ in range(30):  # esperar a que Chromium abra el puerto de depuración
                try:
                    async with s.get(f"{base_cdp}/json", timeout=aiohttp.ClientTimeout(total=3)) as r:
                        paginas = [t for t in await r.json() if t.get("type") == "page"]
                    if paginas and paginas[0].get("webSocketDebuggerUrl"):
                        objetivo = paginas[0]
                        break
                except Exception:  # noqa: BLE001
                    pass
                await asyncio.sleep(0.3)
            if not objetivo:
                raise RenderError("no se pudo hablar con Chromium (CDP) para iniciar sesión")

            async with s.ws_connect(objetivo["webSocketDebuggerUrl"]) as cdp:
                _id = 0

                async def cmd(method: str, params: dict | None = None) -> dict:
                    nonlocal _id
                    _id += 1
                    mio = _id
                    await cdp.send_json({"id": mio, "method": method, "params": params or {}})
                    while True:
                        m = await cdp.receive_json(timeout=10)
                        if m.get("id") == mio:
                            return m

                await cmd("Page.enable")
                # Cargar el origen para que exista el localStorage de ese dominio.
                await cmd("Page.navigate", {"url": self.base})
                await asyncio.sleep(1.5)
                js = (
                    "localStorage.setItem('hassTokens', "
                    + json.dumps(_hass_tokens(self.base, self.token))
                    + "); 'ok'"
                )
                await cmd("Runtime.evaluate", {"expression": js})
                # Ya con sesión, ir al panel.
                await cmd("Page.navigate", {"url": self.url})

    async def arrancar(self) -> str:
        falta = self._falta()
        if falta:
            raise RenderError(f"faltan programas en el addon: {', '.join(falta)}")
        await self._comprobar_alcance()
        self.salida.mkdir(parents=True, exist_ok=True)
        for viejo in self.salida.glob("*.ts"):
            viejo.unlink()
        entorno = {**os.environ, "DISPLAY": self.display}

        await self._lanzar("Xvfb", self.display, "-screen", "0",
                            f"{self.ancho}x{self.alto}x24", "-nolisten", "tcp")
        await asyncio.sleep(1.0)

        # Si hay token, arrancamos en about:blank, inyectamos sesión y luego vamos
        # al panel; si no, cargamos el panel directamente (se verá el login de HA).
        primera = "about:blank" if self.token else self.url
        chrome = _chromium_bin()
        chromium = await asyncio.create_subprocess_exec(
            chrome, "--kiosk", "--no-sandbox", "--disable-gpu",
            "--disable-infobars", "--no-first-run", "--disable-translate",
            f"--remote-debugging-port={self.cdp_port}",
            "--remote-allow-origins=*",
            f"--window-size={self.ancho},{self.alto}",
            "--autoplay-policy=no-user-gesture-required",
            primera, env=entorno,
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
        )
        self._procs.append(chromium)

        if self.token:
            try:
                await self._inyectar_sesion()
            except Exception as err:  # noqa: BLE001
                _LOG.warning("no se pudo iniciar sesión en el render (se verá el "
                             "login): %s", err)
        await asyncio.sleep(3.0)  # que cargue el panel

        # MPEG-TS progresivo (un fichero que crece) en vez de HLS: los
        # reproductores DLNA de LG suelen reproducir TS pero NO HLS. Se añade una
        # pista de audio silencioso porque algunas TVs rechazan vídeo sin audio.
        ts = self.salida / "panel.ts"
        await self._lanzar(
            "ffmpeg", "-y",
            "-f", "x11grab", "-draw_mouse", "0",
            "-video_size", f"{self.ancho}x{self.alto}", "-framerate", str(self.fps),
            "-i", self.display,
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency",
            "-pix_fmt", "yuv420p", "-g", str(self.fps * 2),
            "-c:a", "aac", "-b:a", "64k",
            "-f", "mpegts", "-muxdelay", "0", "-muxpreload", "0",
            str(ts), entorno=entorno,
        )

        for _ in range(100):  # esperar a que empiece a grabar
            if ts.exists() and ts.stat().st_size > 64 * 1024:
                return "panel.ts"
            await asyncio.sleep(0.2)
        await self.parar()
        raise RenderError("ffmpeg no generó el vídeo")

    async def parar(self) -> None:
        for p in reversed(self._procs):
            if p.returncode is None:
                p.terminate()
                try:
                    await asyncio.wait_for(p.wait(), 5)
                except asyncio.TimeoutError:
                    p.kill()
        self._procs.clear()
