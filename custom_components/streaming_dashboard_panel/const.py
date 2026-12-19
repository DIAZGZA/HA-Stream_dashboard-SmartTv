"""Constantes de la integración Streaming dashboard panel."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "streaming_dashboard_panel"
PLATFORMS = ["binary_sensor", "button"]
SCAN_INTERVAL = timedelta(seconds=30)

# Opciones de la entrada de configuración
CONF_HOST = "host"
CONF_MAC = "mac"
CONF_NAME = "name"
CONF_PANEL = "panel"
CONF_CLIENT_KEY = "client_key"

DEFAULT_NAME = "TV"
DEFAULT_PANEL = "/lovelace"

SERVICE_PROJECT_PANEL = "project_panel"

# --- webOS (navegador de la propia TV); lo usa webos.py ---
WEBOS_PUERTO_WS = 3000
WEBOS_PUERTO_WSS = 3001
WEBOS_APP_NAVEGADOR = "com.webos.app.browser"

# Petición de emparejamiento que la TV muestra en pantalla la primera vez.
WEBOS_MANIFIESTO = {
    "manifest": {
        "manifestVersion": 1,
        "appVersion": "1.0",
        "signed": {
            "created": "20060101",
            "appId": "com.diazgza.streamingdashboardpanel",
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

# --- descubrimiento SSDP ---
SSDP_IP = "239.255.255.250"
SSDP_PUERTO = 1900
SSDP_RENDERER = "urn:schemas-upnp-org:device:MediaRenderer:1"
