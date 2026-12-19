<div align="center">

<img src="logo.png" alt="Streaming dashboard panel" width="540">

# 📺 Streaming dashboard panel · for Home Assistant

Übertrage ein Home-Assistant-Dashboard auf deinen Smart-TV: im **Browser des LG-TVs (webOS)**, scharf und interaktiv, oder per **DLNA** auf jedem TV.

[🇪🇸 Español](README.md) · [🇬🇧 English](README.en.md) · [🇫🇷 Français](README.fr.md) · [🇮🇹 Italiano](README.it.md) · **🇩🇪 Deutsch** · [🇵🇹 Português](README.pt.md)


[![Öffne deine Home-Assistant-Instanz und füge dieses Add-on-Repository hinzu.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-Stream_dashboard-SmartTv)
[![Abrir en HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DIAZGZA&repository=HA-Stream_dashboard-SmartTv&category=integration)

</div>

## Was es macht

Beim Start schaltet es den TV ein (Wake-on-LAN) und zeigt das gewählte Dashboard:

- **webOS-Weg (LG-TV):** öffnet das Dashboard im Browser des TVs über dessen SSAP-Protokoll. Scharf, interaktiv und sparsam mit der CPU. Beim ersten Mal fragt der TV auf dem Bildschirm nach Erlaubnis; der Schlüssel wird gespeichert und es fragt nicht mehr.
- **DLNA-Weg (jeder TV):** zeichnet das Dashboard auf einem versteckten Bildschirm und sendet es als Video. Nicht interaktiv.
- **`auto`:** versucht zuerst webOS und fällt sonst auf DLNA zurück.

## Installation

1. In Home Assistant: **Einstellungen → Add-ons → Add-on-Store → ⋮ → Repositories**.
2. Füge diese Adresse ein:
   ```
   https://github.com/DIAZGZA/HA-Stream_dashboard-SmartTv
   ```
3. Installiere **Streaming dashboard panel**, richte es ein (siehe unten) und starte es.


> Du kannst auch den Button **„Zu meinem Home Assistant hinzufügen“** oben benutzen.

## Zwei Wege, es zu nutzen

- **Add-on:** überträgt auf den LG-TV (webOS) **oder per DLNA** auf jeden TV, mit eigener Seite zum Finden von Dashboards und TVs. Das installierst du oben.
- **Integration (HACS):** richte sie unter *Einstellungen → Geräte & Dienste* mit **`config_flow`** ein: sie findet deinen LG-TV, du wählst das **Dashboard aus einer Liste**, und sie legt Schaltflächen „Dashboard übertragen“ / „TV ausschalten“ und einen Dienst für Automatisierungen an. Den webOS-Weg macht sie nativ, ohne Tokens. Installiere sie, indem du dieses Repository zu **HACS** hinzufügst (HACS-Button oben) oder `custom_components/streaming_dashboard_panel` in dein `config/custom_components` kopierst.

## Konfiguration

```yaml
base_url: "http://homeassistant.local:8123"  # dein Home Assistant
paneles:
  - nombre: "Haupt"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Wohnzimmer"
    host: "192.168.1.50"       # IP deines TVs
    mac: "AA:BB:CC:DD:EE:FF"    # zum Einschalten per Wake-on-LAN
    ruta_preferida: "auto"      # auto | webos | dlna
```

> Die Werte sind Beispiele: trage die IP und MAC deines TVs ein.

## Nutzung

Öffne das Panel des Add-ons (Symbol **Proyector** in der Seitenleiste) und tippe das gewünschte Dashboard je TV an, oder rufe es aus einer Automatisierung auf:

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Wohnzimmer","panel":"Haupt"}'
```

Vollständige Dokumentation: [DOCS.de.md](proyector_paneles/DOCS.de.md).

## Danksagung

Gemacht von **DIAZGZA**. Für Home Assistant.
