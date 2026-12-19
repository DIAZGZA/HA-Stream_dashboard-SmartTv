<div align="center">

<img src="logo.png" alt="Streaming dashboard panel" width="540">

# 📺 Streaming dashboard panel · for Home Assistant

Cast a Home Assistant dashboard on your Smart TV: in the **LG TV (webOS) browser**, crisp and interactive, or over **DLNA** on any TV.

[🇪🇸 Español](README.md) · **🇬🇧 English** · [🇫🇷 Français](README.fr.md) · [🇮🇹 Italiano](README.it.md) · [🇩🇪 Deutsch](README.de.md) · [🇵🇹 Português](README.pt.md)


[![Open your Home Assistant instance and add this add-on repository.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-Stream_dashboard-SmartTv)
[![Abrir en HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DIAZGZA&repository=HA-Stream_dashboard-SmartTv&category=integration)

</div>

## What it does

When you launch it, it turns the TV on (Wake-on-LAN) and shows the dashboard you pick:

- **webOS route (LG TV):** opens the dashboard in the TV's own browser over its SSAP protocol. Crisp, interactive and light on CPU. The first time the TV asks for permission on screen; the key is then stored and it never asks again.
- **DLNA route (any TV):** draws the dashboard on a hidden screen and sends it as video. Not interactive.
- **`auto`:** tries webOS first and falls back to DLNA.

## Installation

1. In Home Assistant: **Settings → Add-ons → Add-on store → ⋮ → Repositories**.
2. Paste this address:
   ```
   https://github.com/DIAZGZA/HA-Stream_dashboard-SmartTv
   ```
3. Install **Streaming dashboard panel**, configure it (see below) and start it.


> You can also use the **“Add to my Home Assistant”** button above.

## Two ways to use it

- **Add-on:** casts to the LG (webOS) TV **or over DLNA** on any TV, with its own page to find panels and TVs. It's what you install above.
- **Integration (HACS):** set it up from *Settings → Devices & services* with **`config_flow`**: it discovers your LG TV, you pick the **panel from a list**, and it creates “Cast panel” / “Turn off” buttons and a service for automations. It runs the webOS route natively, without tokens. Install it by adding this repository to **HACS** (HACS button above) or by copying `custom_components/streaming_dashboard_panel` into your `config/custom_components`.

## Configuration

```yaml
base_url: "http://homeassistant.local:8123"  # your Home Assistant
paneles:
  - nombre: "Main"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Living room"
    host: "192.168.1.50"       # your TV's IP
    mac: "AA:BB:CC:DD:EE:FF"    # to turn it on with Wake-on-LAN
    ruta_preferida: "auto"      # auto | webos | dlna
```

> The values are examples: put your own TV's IP and MAC.

## Use

Open the add-on's panel (**Proyector** icon in the sidebar) and tap the dashboard you want on each TV, or call it from an automation:

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Living room","panel":"Main"}'
```

Full documentation: [DOCS.en.md](proyector_paneles/DOCS.en.md).

## Credits

Made by **DIAZGZA**. For Home Assistant.
