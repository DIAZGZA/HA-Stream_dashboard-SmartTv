"""Prueba la parte que no necesita la TV: mensajes, fallback y URLs."""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import wol, webos, dlna, descubrir
from app.main import url_panel, busca, Proyector


def test_wol():
    p = wol.paquete_magico("AA:BB:CC:DD:EE:FF")
    assert len(p) == 102 and p[:6] == b"\xff"*6 and p[6:12] == bytes.fromhex("AABBCCDDEEFF")
    assert wol.paquete_magico("aabbccddeeff") == p
    try:
        wol.normalizar_mac("nope"); assert False
    except ValueError: pass


def test_webos_mensajes():
    assert webos.mensaje_registro(None)["type"] == "register"
    assert "client-key" not in webos.mensaje_registro(None)["payload"]
    assert webos.mensaje_registro("K")["payload"]["client-key"] == "K"
    m = webos.mensaje_abrir_navegador("p1", "http://x:8123/a")
    assert m["uri"] == "ssap://system.launcher/launch"
    assert m["payload"]["id"] == "com.webos.app.browser"
    assert m["payload"]["params"]["target"] == "http://x:8123/a"


def test_dlna_mensajes():
    assert b"M-SEARCH" in dlna.peticion_msearch(dlna.AVTRANSPORT)
    assert dlna.cabecera("A: 1\r\nLOCATION: http://x/d.xml\r\n", "location") == "http://x/d.xml"
    cuerpo = dlna.cuerpo_set_uri("http://ip:8099/hls/panel.m3u8?a=1&b=2")
    assert "SetAVTransportURI" in cuerpo and "&amp;" in cuerpo
    assert "<Speed>1</Speed>" in dlna.cuerpo_play()


def test_dlna_descripcion():
    xml = """<root xmlns="urn:schemas-upnp-org:device-1-0"><device><serviceList>
      <service><serviceType>urn:schemas-upnp-org:service:RenderingControl:1</serviceType>
        <controlURL>/rc</controlURL></service>
      <service><serviceType>urn:schemas-upnp-org:service:AVTransport:1</serviceType>
        <controlURL>/upnp/control/AVTransport1</controlURL></service>
    </serviceList></device></root>"""
    u = dlna.control_avtransport_de_xml(xml, "http://192.168.1.50:1980/desc.xml")
    assert u == "http://192.168.1.50:1980/upnp/control/AVTransport1"


def test_descubrir_paneles():
    # get_panels devuelve un dict por url_path; incluye paneles del sistema (energy)
    panels = {
        "lovelace": {"title": None, "component_name": "lovelace"},
        "energy": {"title": "Energía", "component_name": "energy"},
        "lovelace-tv": {"title": "TV", "component_name": "lovelace"},
        "config": {"title": "Ajustes"},        # debe saltarse
        "panel-sol": {"title": None},           # sin título -> desde la ruta
    }
    ps = descubrir.paneles_de_resultado(panels)
    rutas = [p["ruta"] for p in ps]
    assert "/energy" in rutas and {"nombre": "Energía", "ruta": "/energy"} in ps
    assert "/lovelace-tv" in rutas
    assert "/config" not in rutas              # panel de sistema, saltado
    assert {"nombre": "Panel Sol", "ruta": "/panel-sol"} in ps  # título desde la ruta
    assert rutas.count("/lovelace") == 1       # no se duplica el por defecto


def test_descubrir_websocket_url():
    assert descubrir._url_websocket("http://supervisor/core") == "ws://supervisor/core/websocket"
    assert descubrir._url_websocket("http://ha.local:8123") == "ws://ha.local:8123/api/websocket"
    assert descubrir._url_websocket("https://ha.local:8123") == "wss://ha.local:8123/api/websocket"


def test_descubrir_tv_de_descripcion():
    xml = """<root xmlns="urn:schemas-upnp-org:device-1-0"><device>
      <friendlyName>LG Salón</friendlyName></device></root>"""
    assert descubrir.tv_de_descripcion(xml, "http://192.168.1.50:1980/d.xml") == \
        {"nombre": "LG Salón", "host": "192.168.1.50"}
    # sin nombre -> usa la IP; XML roto -> None
    assert descubrir.tv_de_descripcion("<root/>", "http://1.2.3.4:80/d") == {"nombre": "1.2.3.4", "host": "1.2.3.4"}
    assert descubrir.tv_de_descripcion("no es xml", "http://1.2.3.4/d") is None


def test_url_y_busca():
    assert url_panel("http://ha:8123/", "/lovelace/0") == "http://ha:8123/lovelace/0"
    assert busca([{"nombre":"a"},{"nombre":"b"}], "b")["nombre"] == "b"
    assert busca([], "x") is None


def test_fallback():
    op = {"base_url":"http://ha:8123","paneles":[{"nombre":"P","ruta":"/t/0"}],
          "tvs":[{"nombre":"Salon","host":"1.2.3.4","ruta_preferida":"auto"}]}
    proy = Proyector(op)
    pasos = []
    async def webos_falla(tv,url): pasos.append(("webos",url)); raise webos.WebosError("no")
    async def dlna_ok(tv,url): pasos.append(("dlna",url))
    proy.por_webos, proy.por_dlna = webos_falla, dlna_ok
    r = asyncio.run(proy.proyectar("Salon","P",""))
    assert r == {"ok":True,"ruta":"dlna","url":"http://ha:8123/t/0"}
    assert [p[0] for p in pasos] == ["webos","dlna"]

    # ruta forzada webos: no debe tocar dlna
    pasos.clear()
    r = asyncio.run(proy.proyectar("Salon","P","dlna"))
    assert [p[0] for p in pasos] == ["dlna"]


if __name__ == "__main__":
    import traceback
    fns = [v for k,v in sorted(globals().items()) if k.startswith("test_")]
    ok = 0
    for f in fns:
        try:
            f(); ok += 1; print("OK ", f.__name__)
        except Exception:
            print("FALLO", f.__name__); traceback.print_exc()
    print(f"\n{ok}/{len(fns)} pruebas pasan")
    sys.exit(0 if ok == len(fns) else 1)
