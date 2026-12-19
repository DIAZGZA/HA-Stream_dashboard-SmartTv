"""Servidor del addon: recibe la orden de proyectar y elige la ruta.

«auto» / «las dos»: primero intenta el navegador de la TV (webOS) y, si no
responde, cae al vídeo por DLNA.
"""

from __future__ import annotations

import asyncio
import json
import logging
import socket
from pathlib import Path
from urllib.parse import urlparse

from aiohttp import web

from . import dlna, webos, wol
from .render import RenderError, RenderHLS

_LOG = logging.getLogger("proyector")
DATOS = Path("/data")
CLAVES = DATOS / "claves.json"
HLS_DIR = DATOS / "hls"
PUERTO = 8099


def cargar_opciones() -> dict:
    f = DATOS / "options.json"
    return json.loads(f.read_text("utf-8")) if f.exists() else {}


def cargar_claves() -> dict[str, str]:
    return json.loads(CLAVES.read_text("utf-8")) if CLAVES.exists() else {}


def guardar_clave(host: str, clave: str) -> None:
    d = cargar_claves()
    d[host] = clave
    CLAVES.write_text(json.dumps(d, indent=2), "utf-8")


def ip_hacia(host: str) -> str:
    """IP local con la que se llega a 'host' (para que la TV sepa dónde pedir el vídeo)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect((host, 80))
        return s.getsockname()[0]
    finally:
        s.close()


def url_panel(base: str, ruta: str) -> str:
    return base.rstrip("/") + "/" + ruta.lstrip("/")


def busca(lista: list[dict], nombre: str, clave: str = "nombre") -> dict | None:
    return next((x for x in lista if x.get(clave) == nombre), None)


class Proyector:
    def __init__(self, opciones: dict):
        self.op = opciones
        self.base = opciones.get("base_url", "http://homeassistant.local:8123")
        self.paneles = opciones.get("paneles", [])
        self.tvs = opciones.get("tvs", [])
        self._render: RenderHLS | None = None

    def _url(self, panel: str) -> str:
        p = busca(self.paneles, panel) or (self.paneles[0] if self.paneles else None)
        if not p:
            raise web.HTTPBadRequest(text="no hay paneles configurados")
        return url_panel(self.base, p["ruta"])

    # ---- ruta A: navegador de la TV ----
    async def por_webos(self, tv: dict, url: str) -> None:
        if tv.get("mac"):
            try:
                wol.despertar(tv["mac"])
                await asyncio.sleep(3)
            except Exception as err:  # noqa: BLE001
                _LOG.info("WOL no enviado a %s: %s", tv["nombre"], err)
        clave = cargar_claves().get(tv["host"])
        cliente = webos.ClienteWebos(tv["host"], clave)
        nueva = await cliente.conectar()
        try:
            if nueva and nueva != clave:
                guardar_clave(tv["host"], nueva)
            await cliente.abrir_navegador(url)
        finally:
            await cliente.cerrar()

    # ---- ruta B: vídeo por DLNA ----
    async def por_dlna(self, tv: dict, url: str) -> None:
        if tv.get("mac"):
            try:
                wol.despertar(tv["mac"])
                await asyncio.sleep(3)
            except Exception:  # noqa: BLE001
                pass
        locations = await dlna.descubrir()
        location = next((l for l in locations if urlparse(l).hostname == tv["host"]), None)
        if not location:
            raise dlna.DlnaError(f"no se encontró el reproductor DLNA de {tv['host']}")
        if self._render:
            await self._render.parar()
        self._render = RenderHLS(url, HLS_DIR)
        nombre = await self._render.arrancar()
        mi_ip = ip_hacia(tv["host"])
        stream = f"http://{mi_ip}:{PUERTO}/hls/{nombre}"
        await dlna.reproducir(location, stream)

    async def proyectar(self, tv_nombre: str, panel: str, ruta: str) -> dict:
        tv = busca(self.tvs, tv_nombre)
        if not tv:
            raise web.HTTPBadRequest(text=f"no conozco la TV {tv_nombre!r}")
        url = self._url(panel)
        quiere = ruta or tv.get("ruta_preferida", "auto")
        errores = {}
        rutas = {"webos": ["webos"], "dlna": ["dlna"]}.get(quiere, ["webos", "dlna"])
        for r in rutas:
            try:
                await (self.por_webos if r == "webos" else self.por_dlna)(tv, url)
                return {"ok": True, "ruta": r, "url": url}
            except Exception as err:  # noqa: BLE001
                errores[r] = str(err)
                _LOG.warning("ruta %s falló en %s: %s", r, tv_nombre, err)
        raise web.HTTPBadGateway(text=json.dumps({"ok": False, "errores": errores}))

    async def parar(self, tv_nombre: str) -> dict:
        tv = busca(self.tvs, tv_nombre)
        if tv:
            clave = cargar_claves().get(tv["host"])
            try:
                async with webos.ClienteWebos(tv["host"], clave) as c:
                    await c.apagar()
            except Exception:  # noqa: BLE001
                pass
        if self._render:
            await self._render.parar()
            self._render = None
        return {"ok": True}


async def h_proyectar(req: web.Request) -> web.Response:
    cuerpo = await req.json() if req.can_read_body else {}
    datos = {**dict(req.query), **cuerpo}
    res = await req.app["proy"].proyectar(
        datos.get("tv", ""), datos.get("panel", ""), datos.get("ruta", "")
    )
    return web.json_response(res)


async def h_parar(req: web.Request) -> web.Response:
    datos = await req.json() if req.can_read_body else dict(req.query)
    return web.json_response(await req.app["proy"].parar(datos.get("tv", "")))


async def h_inicio(req: web.Request) -> web.Response:
    proy = req.app["proy"]
    filas = "".join(
        f'<tr><td>{t["nombre"]}</td>'
        + "".join(
            f'<td><button onclick="p(\'{t["nombre"]}\',\'{pa["nombre"]}\')">{pa["nombre"]}</button></td>'
            for pa in proy.paneles
        )
        + f'<td><button onclick="x(\'{t["nombre"]}\')">Apagar</button></td></tr>'
        for t in proy.tvs
    )
    html = f"""<!doctype html><meta charset=utf-8><title>Proyector de Paneles</title>
<style>body{{font:16px system-ui;margin:24px}}button{{margin:3px;padding:8px 12px}}td{{padding:4px}}</style>
<h2>Proyector de Paneles</h2><table>{filas}</table><p id=r></p>
<script>
async function p(tv,panel){{r.textContent='Proyectando…';
 const q=await fetch('proyectar',{{method:'POST',headers:{{'content-type':'application/json'}},body:JSON.stringify({{tv,panel}})}});
 r.textContent=await q.text();}}
async function x(tv){{await fetch('parar',{{method:'POST',headers:{{'content-type':'application/json'}},body:JSON.stringify({{tv}})}});r.textContent='Apagada';}}
</script>"""
    return web.Response(text=html, content_type="text/html")


def crear_app() -> web.Application:
    HLS_DIR.mkdir(parents=True, exist_ok=True)
    app = web.Application()
    app["proy"] = Proyector(cargar_opciones())
    app.add_routes([
        web.get("/", h_inicio),
        web.post("/proyectar", h_proyectar),
        web.get("/proyectar", h_proyectar),
        web.post("/parar", h_parar),
        web.static("/hls", HLS_DIR),
    ])
    return app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    web.run_app(crear_app(), host="0.0.0.0", port=PUERTO)


if __name__ == "__main__":
    main()
