"""Ruta B: dibuja el panel con un navegador oculto y lo convierte en vídeo HLS.

Monta una pantalla virtual (Xvfb), abre Chromium a pantalla completa con la
URL del panel y graba esa pantalla con ffmpeg en trozos HLS que luego sirve el
servidor del addon. Es la parte más pesada y la que hay que probar en tu TV.
"""

from __future__ import annotations

import asyncio
import os
import shutil
from pathlib import Path


class RenderError(Exception):
    pass


class RenderHLS:
    def __init__(self, url: str, salida: Path, ancho: int = 1920, alto: int = 1080,
                 fps: int = 15, display: str = ":99"):
        self.url = url
        self.salida = salida
        self.ancho, self.alto, self.fps = ancho, alto, fps
        self.display = display
        self._procs: list[asyncio.subprocess.Process] = []

    def _falta(self) -> list[str]:
        return [b for b in ("Xvfb", "chromium", "ffmpeg") if shutil.which(b) is None]

    async def _lanzar(self, *args: str) -> asyncio.subprocess.Process:
        p = await asyncio.create_subprocess_exec(
            *args, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL
        )
        self._procs.append(p)
        return p

    async def arrancar(self) -> str:
        falta = self._falta()
        if falta:
            raise RenderError(f"faltan programas en el addon: {', '.join(falta)}")
        self.salida.mkdir(parents=True, exist_ok=True)
        for viejo in self.salida.glob("*.ts"):
            viejo.unlink()
        entorno = {**os.environ, "DISPLAY": self.display}

        await self._lanzar("Xvfb", self.display, "-screen", "0", f"{self.ancho}x{self.alto}x24", "-nolisten", "tcp")
        await asyncio.sleep(1.0)

        chromium = await asyncio.create_subprocess_exec(
            "chromium", "--kiosk", "--no-sandbox", "--disable-gpu",
            "--disable-infobars", "--no-first-run", "--disable-translate",
            f"--window-size={self.ancho},{self.alto}", "--autoplay-policy=no-user-gesture-required",
            self.url, env=entorno,
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
        )
        self._procs.append(chromium)
        await asyncio.sleep(3.0)  # que cargue el panel

        m3u8 = self.salida / "panel.m3u8"
        ff = await asyncio.create_subprocess_exec(
            "ffmpeg", "-y", "-f", "x11grab", "-draw_mouse", "0",
            "-video_size", f"{self.ancho}x{self.alto}", "-framerate", str(self.fps),
            "-i", self.display,
            "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency",
            "-pix_fmt", "yuv420p", "-g", str(self.fps * 2), "-f", "hls",
            "-hls_time", "2", "-hls_list_size", "6", "-hls_flags", "delete_segments",
            str(m3u8), env=entorno,
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
        )
        self._procs.append(ff)

        for _ in range(50):  # esperar a que exista la lista
            if m3u8.exists():
                return "panel.m3u8"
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
