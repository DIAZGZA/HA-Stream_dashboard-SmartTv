"""Ruta B: enviar un vídeo a la TV por DLNA/UPnP.

Busca el reproductor de la TV en la red (SSDP), lee su descripción para
encontrar el servicio AVTransport y le dice que reproduzca una dirección.
"""

from __future__ import annotations

import asyncio
import socket
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

import aiohttp

from .const import AVTRANSPORT, RENDERER, SSDP_IP, SSDP_PUERTO


class DlnaError(Exception):
    pass


def peticion_msearch(objetivo: str, espera: int = 2) -> bytes:
    """Mensaje SSDP M-SEARCH que se manda al grupo multicast."""
    return (
        "M-SEARCH * HTTP/1.1\r\n"
        f"HOST: {SSDP_IP}:{SSDP_PUERTO}\r\n"
        'MAN: "ssdp:discover"\r\n'
        f"MX: {espera}\r\n"
        f"ST: {objetivo}\r\n"
        "\r\n"
    ).encode()


def cabecera(texto: str, nombre: str) -> str | None:
    """Saca una cabecera (p. ej. LOCATION) de una respuesta SSDP."""
    for linea in texto.splitlines():
        if ":" in linea and linea.split(":", 1)[0].strip().upper() == nombre.upper():
            return linea.split(":", 1)[1].strip()
    return None


def cuerpo_set_uri(uri: str, metadatos: str = "") -> str:
    """SOAP de SetAVTransportURI."""
    meta = metadatos.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    url = uri.replace("&", "&amp;")
    return (
        '<?xml version="1.0"?>'
        '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"'
        ' s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
        "<s:Body>"
        f'<u:SetAVTransportURI xmlns:u="{AVTRANSPORT}">'
        "<InstanceID>0</InstanceID>"
        f"<CurrentURI>{url}</CurrentURI>"
        f"<CurrentURIMetaData>{meta}</CurrentURIMetaData>"
        "</u:SetAVTransportURI></s:Body></s:Envelope>"
    )


def cuerpo_play() -> str:
    return (
        '<?xml version="1.0"?>'
        '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"'
        ' s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
        "<s:Body>"
        f'<u:Play xmlns:u="{AVTRANSPORT}"><InstanceID>0</InstanceID><Speed>1</Speed></u:Play>'
        "</s:Body></s:Envelope>"
    )


async def descubrir(timeout: float = 3.0) -> list[str]:
    """Devuelve las URL de descripción (LOCATION) de los reproductores vistos."""
    loop = asyncio.get_running_loop()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    sock.bind(("", 0))
    sock.setblocking(False)
    locations: set[str] = set()
    try:
        for objetivo in (RENDERER, AVTRANSPORT):
            sock.sendto(peticion_msearch(objetivo), (SSDP_IP, SSDP_PUERTO))
        fin = loop.time() + timeout
        while loop.time() < fin:
            try:
                datos, _ = await asyncio.wait_for(loop.sock_recvfrom(sock, 2048), fin - loop.time())
            except asyncio.TimeoutError:
                break
            loc = cabecera(datos.decode("utf-8", "replace"), "LOCATION")
            if loc:
                locations.add(loc)
    finally:
        sock.close()
    return sorted(locations)


def control_avtransport_de_xml(xml: str, location: str) -> str | None:
    """Saca de la descripción (XML) la URL de control de AVTransport."""
    raiz = ET.fromstring(xml)
    ns = {"u": "urn:schemas-upnp-org:device-1-0"}
    for serv in raiz.iter("{urn:schemas-upnp-org:device-1-0}service"):
        tipo = serv.findtext("u:serviceType", "", ns)
        if tipo and tipo.startswith("urn:schemas-upnp-org:service:AVTransport"):
            control = serv.findtext("u:controlURL", "", ns)
            if control:
                return urljoin(location, control)
    return None


async def _control_avtransport(sesion: aiohttp.ClientSession, location: str) -> str | None:
    """Lee la descripción del aparato y devuelve la URL de control de AVTransport."""
    async with sesion.get(location, timeout=aiohttp.ClientTimeout(total=5)) as r:
        xml = await r.text()
    return control_avtransport_de_xml(xml, location)


async def _soap(sesion, control_url, accion, cuerpo) -> None:
    cab = {
        "Content-Type": 'text/xml; charset="utf-8"',
        "SOAPAction": f'"{AVTRANSPORT}#{accion}"',
    }
    async with sesion.post(control_url, data=cuerpo.encode(), headers=cab,
                           timeout=aiohttp.ClientTimeout(total=5)) as r:
        if r.status >= 400:
            raise DlnaError(f"{accion} falló: HTTP {r.status}")


async def reproducir(location: str, uri: str) -> None:
    """Dice al reproductor de 'location' que ponga el vídeo 'uri'."""
    async with aiohttp.ClientSession() as sesion:
        control = await _control_avtransport(sesion, location)
        if not control:
            raise DlnaError("la TV no expone AVTransport (no admite reproducir por DLNA)")
        await _soap(sesion, control, "SetAVTransportURI", cuerpo_set_uri(uri))
        await _soap(sesion, control, "Play", cuerpo_play())
