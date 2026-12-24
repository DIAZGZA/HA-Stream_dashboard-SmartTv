"""Servidor del addon: recibe la orden de proyectar y elige la ruta.

«auto» / «las dos»: primero intenta el navegador de la TV (webOS) y, si no
responde, cae al vídeo por DLNA.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import socket
from pathlib import Path
from urllib.parse import urlparse

from aiohttp import web

from . import descubrir, dlna, webos, wol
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
        self.base = opciones.get("base_url", "")
        self.paneles = opciones.get("paneles", [])
        self.tvs = opciones.get("tvs", [])
        self._render: RenderHLS | None = None
        self._base_cache: str | None = None

    async def _resolver_base(self) -> str:
        """URL con la que la TV abre Home Assistant: la de 'base_url' o, si está
        vacía, la que Home Assistant diga de sí mismo (internal/external)."""
        if (self.base or "").strip():
            return self.base.strip().rstrip("/")
        if not self._base_cache:
            self._base_cache = await descubrir.url_base_de_ha(
                self.base, self.op.get("ha_token", "")
            )
        return self._base_cache

    def _ruta_de(self, panel: str) -> str:
        if panel.startswith("/"):
            return panel
        p = busca(self.paneles, panel) or (self.paneles[0] if self.paneles else None)
        if not p:
            raise web.HTTPBadRequest(text="no hay paneles configurados")
        return p["ruta"]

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
        self._render = RenderHLS(url, HLS_DIR, token=self.op.get("ha_token", ""))
        nombre = await self._render.arrancar()
        mi_ip = ip_hacia(tv["host"])
        stream = f"http://{mi_ip}:{PUERTO}/hls/{nombre}"
        await dlna.reproducir(location, stream)

    async def proyectar(self, tv_nombre: str, panel: str, ruta: str) -> dict:
        # CAMBIO 1: busca por nombre o por host
        tv = busca(self.tvs, tv_nombre) or busca(self.tvs, tv_nombre, clave="host")
        # CAMBIO 2: si no existe y parece una IP, se crea al vuelo
        if not tv:
            if tv_nombre.count(".") == 3:
                tv = {"nombre": tv_nombre, "host": tv_nombre, "ruta_preferida": "auto"}
            else:
                raise web.HTTPBadRequest(text=f"no conozco la TV {tv_nombre!r}")
        # CAMBIO 3: si el panel empieza por "/" se trata como ruta directa
        ruta_panel = self._ruta_de(panel)
        try:
            base = await self._resolver_base()
        except Exception as err:  # noqa: BLE001
            raise web.HTTPBadGateway(text=json.dumps({"ok": False, "error": str(err)}))
        url = url_panel(base, ruta_panel)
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
        tv = busca(self.tvs, tv_nombre) or busca(self.tvs, tv_nombre, clave="host")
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


# --- NUEVO: descubrir paneles de HA ---
async def h_paneles(req: web.Request) -> web.Response:
    proy = req.app["proy"]
    try:
        paneles = await descubrir.listar_paneles(
            base_url=proy.base,
            token_manual=proy.op.get("ha_token", ""),
        )
        return web.json_response({"ok": True, "paneles": paneles})
    except Exception as err:  # noqa: BLE001
        _LOG.warning("error listando paneles: %s", err)
        return web.json_response({"ok": False, "error": str(err)})


# --- NUEVO: descubrir TVs en la red ---
async def h_tvs(req: web.Request) -> web.Response:
    try:
        tvs = await descubrir.descubrir_tvs()
        return web.json_response({"ok": True, "tvs": tvs})
    except Exception as err:  # noqa: BLE001
        _LOG.warning("error descubriendo TVs: %s", err)
        return web.json_response({"ok": False, "error": str(err)})


async def h_media(req: web.Request) -> web.StreamResponse:
    """Sirve el vídeo MPEG-TS que crece (panel.ts) a la TV por DLNA, en streaming.

    Añade las cabeceras DLNA que esperan los reproductores (LG incluido) y, en el
    GET, va enviando los bytes a medida que ffmpeg los escribe («tail -f»)."""
    nombre = req.match_info["nombre"]
    ruta = HLS_DIR / nombre
    headers = {
        "Content-Type": "video/mpeg",
        "contentFeatures.dlna.org": (
            "DLNA.ORG_OP=00;DLNA.ORG_CI=0;"
            "DLNA.ORG_FLAGS=01700000000000000000000000000000"
        ),
        "transferMode.dlna.org": "Streaming",
        "Accept-Ranges": "none",
    }
    if req.method == "HEAD":
        return web.Response(status=200, headers=headers)
    for _ in range(100):  # esperar a que ffmpeg cree el fichero
        if ruta.exists():
            break
        await asyncio.sleep(0.2)
    if not ruta.exists():
        raise web.HTTPNotFound()
    resp = web.StreamResponse(status=200, headers=headers)
    await resp.prepare(req)
    try:
        with open(ruta, "rb") as f:
            vacios = 0
            while True:
                trozo = f.read(188 * 1024)  # múltiplo del paquete TS (188)
                if trozo:
                    vacios = 0
                    await resp.write(trozo)
                else:
                    vacios += 1
                    if vacios > 1200:  # ~120 s sin datos nuevos: terminar
                        break
                    await asyncio.sleep(0.1)
    except (ConnectionResetError, asyncio.CancelledError):
        pass
    finally:
        with contextlib.suppress(Exception):
            await resp.write_eof()
    return resp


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
    html = f"""<!doctype html><meta charset=utf-8><title>Streaming dashboard panel</title>
<style>
body{{font:16px system-ui;margin:24px}}
button{{margin:3px;padding:8px 12px}}
td{{padding:4px}}
select{{padding:6px;min-width:180px}}
</style>
<h2>Streaming dashboard panel</h2>

<h3>Detectar</h3>
<p>
  <button onclick="cargarPaneles()">Buscar paneles de HA</button>
  <select id=selPanel><option value="">—</option></select>
  <button onclick="cargarTvs()">Buscar TVs en la red</button>
  <select id=selTv><option value="">—</option></select>
  <button onclick="proyectarElegido()">Proyectar</button>
</p>

<h3>Configurados</h3>
<table>{filas}</table>
<p id=r></p>

<script>
const selPanel=document.getElementById('selPanel');
const selTv=document.getElementById('selTv');
async function cargarPaneles(){{
  selPanel.innerHTML='<option>cargando…</option>';
  const j=await (await fetch('paneles')).json();
  if(!j.ok){{selPanel.innerHTML='<option>'+j.error+'</option>';return;}}
  selPanel.innerHTML='<option value="">—</option>'+j.paneles.map(p=>
    `<option value="${{p.ruta}}">${{p.nombre}} (${{p.ruta}})</option>`).join('');
}}
async function cargarTvs(){{
  selTv.innerHTML='<option>buscando…</option>';
  const j=await (await fetch('tvs')).json();
  if(!j.ok){{selTv.innerHTML='<option>'+j.error+'</option>';return;}}
  selTv.innerHTML='<option value="">—</option>'+j.tvs.map(t=>
    `<option value="${{t.host}}">${{t.nombre}} — ${{t.host}}</option>`).join('');
}}
async function proyectarElegido(){{
  const ruta=selPanel.value, host=selTv.value;
  if(!ruta||!host){{r.textContent='Elige TV y panel';return;}}
  r.textContent='Proyectando…';
  const q=await fetch('proyectar',{{method:'POST',headers:{{'content-type':'application/json'}},
    body:JSON.stringify({{tv:host,panel:ruta}})}});
  r.textContent=await q.text();
}}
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
        web.get("/paneles", h_paneles),   # NUEVO
        web.get("/tvs", h_tvs),           # NUEVO
        web.get("/hls/{nombre}", h_media),
        web.head("/hls/{nombre}", h_media),
    ])
    return app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    web.run_app(crear_app(), host="0.0.0.0", port=PUERTO)


if __name__ == "__main__":
    main()