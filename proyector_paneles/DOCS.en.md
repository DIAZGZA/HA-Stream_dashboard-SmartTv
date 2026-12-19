# Streaming dashboard panel

[🇪🇸 Español](DOCS.md) · **🇬🇧 English** · [🇫🇷 Français](DOCS.fr.md) · [🇮🇹 Italiano](DOCS.it.md) · [🇩🇪 Deutsch](DOCS.de.md) · [🇵🇹 Português](DOCS.pt.md)

Cast a Home Assistant dashboard on your Smart TV. Two routes: the LG TV (webOS) browser or DLNA.

## Options

| Option | What it is |
|---|---|
| `base_url` | Address of your Home Assistant, e.g. `http://homeassistant.local:8123`. |
| `paneles` | List of dashboards: each with `nombre` (name) and `ruta` (the URL part, e.g. `/lovelace-tv/0`). |
| `tvs` | List of TVs: `nombre`, `host` (IP), `mac` (optional, for Wake-on-LAN) and `ruta_preferida` (`auto`, `webos` or `dlna`). |

## The two routes

### webOS (LG TV) — recommended
Opens the dashboard in the TV's own browser over the SSAP protocol (the same one the LG remote app uses). Crisp, interactive and light on CPU.

- The **first time** the TV shows a prompt asking for permission: accept it with the remote. The key is saved in `/data` and it won't ask again.
- The TV must have **“LG Connect Apps” / “Mobile TV On”** enabled for power-on and network control.

### DLNA — any TV
Draws the dashboard on a hidden screen (Xvfb + Chromium) and sends it as video (ffmpeg → HLS) served by the add-on itself. Not interactive and heavier on CPU.

> Note: some LG DLNA players do not play HLS this way. If your TV is an LG, use the webOS route.

## Power-on (Wake-on-LAN)
If you set the TV's `mac`, the add-on sends a “magic packet” to turn it on before casting. The TV must have network power-on enabled.

## Calling it from an automation

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salón","panel":"Principal"}'
  apagar_salon:
    url: "http://localhost:8099/parar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salón"}'
```

## If something doesn't work
- **TV won't turn on:** check the `mac` and that network power-on is enabled.
- **Browser won't open:** accept the permission prompt on the TV the first time; make sure “LG Connect Apps” is on.
- **DLNA won't play:** if it's an LG, use the `webos` route.
