"""Valores fijos del proyector de paneles."""

from __future__ import annotations

NOMBRE = "Streaming dashboard panel"

# --- webOS (navegador de la propia TV) ---
WEBOS_PUERTO_WS = 3000       # ws:// sin cifrar
WEBOS_PUERTO_WSS = 3001      # wss:// con TLS (certificado propio de la TV)
WEBOS_APP_NAVEGADOR = "com.webos.app.browser"

# Petición de emparejamiento que la TV muestra en pantalla la primera vez.
# No lleva ningún dato de la casa: es la plantilla estándar de webOS.
WEBOS_MANIFIESTO = {
    "manifest": {
        "manifestVersion": 1,
        "appVersion": "1.0",
        "signed": {
            "created": "20060101",
            "appId": "com.diazgza.proyectorpaneles",
            "vendorId": "com.diazgza",
            "localizedAppNames": {"": "Streaming dashboard panel"},
            "localizedVendorNames": {"": "DIAZGZA"},
            "permissions": ["LAUNCH", "CONTROL_POWER", "READ_INSTALLED_APPS"],
            "serial": "0",
        },
        "permissions": [
            "LAUNCH",
            "CONTROL_POWER",
            "READ_INSTALLED_APPS",
            "CONTROL_DISPLAY",
            "APP_TO_APP",
        ],
        "signatures": [],
    },
    "pairingType": "PROMPT",
}

# --- DLNA / UPnP ---
SSDP_IP = "239.255.255.250"
SSDP_PUERTO = 1900
AVTRANSPORT = "urn:schemas-upnp-org:service:AVTransport:1"
RENDERER = "urn:schemas-upnp-org:device:MediaRenderer:1"

# --- Vídeo (ruta DLNA) ---
# webOS reproduce HLS; se sirve desde el propio addon.
HLS_NOMBRE = "panel.m3u8"
