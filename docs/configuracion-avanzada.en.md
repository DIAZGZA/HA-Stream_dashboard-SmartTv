# Advanced configuration

[🇪🇸 Español](configuracion-avanzada.md) · **🇬🇧 English** · [🇫🇷 Français](configuracion-avanzada.fr.md) · [🇮🇹 Italiano](configuracion-avanzada.it.md) · [🇩🇪 Deutsch](configuracion-avanzada.de.md) · [🇵🇹 Português](configuracion-avanzada.pt.md)

Full guide for **Streaming dashboard panel**: all options, how to get a panel's path, the two casting routes, the add-on API and automation examples.

> Something not working? See **[Troubleshooting](solucion-de-errores.en.md)**.

---

## 1. Options

```yaml
base_url: "http://homeassistant.local:8123"
ha_token: ""            # empty inside HAOS (see below)
paneles:
  - nombre: "Main"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Living room"
    host: "192.168.1.50"
    mac: "AA:BB:CC:DD:EE:FF"
    ruta_preferida: "auto"
```

| Option | What it is |
|---|---|
| `base_url` | Address of your Home Assistant. Only used for testing outside HAOS; inside HAOS the add-on talks to the core through the Supervisor proxy. |
| `ha_token` | **Leave it empty.** Not needed inside HAOS: the automatic Supervisor token is used. Fill it only when testing the add-on outside HAOS (see §6). |
| `paneles` | List of panels. Each with `nombre` (shown name) and `ruta` (the URL part, see §2). |
| `tvs` | List of TVs. Each with `nombre`, `host` (IP), `mac` (optional, to power on) and `ruta_preferida`. |
| `ruta_preferida` | `auto` (try webOS, fall back to DLNA), `webos` (TV browser only) or `dlna` (video only). |

---

## 2. How to get a panel's "ruta"

The `ruta` is whatever comes **after** your Home Assistant address.

- Open the dashboard in the browser and look at the address bar:
  `http://homeassistant.local:8123/lovelace-tv/0`
  → the path is **`/lovelace-tv/0`**.
- `lovelace-tv` is the dashboard's *url_path*; `0` is the **view** (first tab). The second would be `/lovelace-tv/1`, etc. Named views also work: `/lovelace-tv/energy`.
- The default panel ("Overview") is **`/lovelace`**.

The **Find HA panels** button on the add-on page lists the dashboards already resolved, so you don't have to type the path by hand.

---

## 3. webOS route (LG TV) — recommended

Opens the panel in the **TV's own browser** over the **SSAP** protocol (the same one the LG remote app uses). Crisp, interactive and light on CPU.

- **First use:** the TV shows an on-screen prompt asking for permission. Accept it with the remote. The key is saved in `/data/claves.json` inside the add-on and it **won't ask again**.
- **TV requirement:** enable **“LG Connect Apps”** / **“Mobile TV On”** (depending on model) to allow power-on and network control. Usually under *Settings → General → External devices* or *Settings → Connection*.
- SSAP ports: `3000` (ws) and `3001` (wss). The add-on tries both.

---

## 4. DLNA route — any TV

Draws the panel on a **hidden screen** (Xvfb + Chromium) and sends it as **video** (ffmpeg → HLS) served by the add-on itself. Not interactive and heavier on CPU.

> ⚠️ **Note:** many LG DLNA players **do not play HLS** this way. If your TV is an LG, use the **webOS** route. DLNA is the plan B for TVs without a controllable browser.

---

## 5. Power-on with Wake-on-LAN

If you set the TV's `mac`, the add-on sends a "magic packet" to turn it on before casting. The TV must have **network power-on** enabled (on LG, the same “LG Connect Apps” / “Mobile TV On” option).

---

## 6. Do you need a token? No

Inside Home Assistant OS, the Supervisor automatically injects the `SUPERVISOR_TOKEN` variable and the add-on talks to the core at `ws://supervisor/core/websocket`. For this to work:

- `config.yaml` declares `homeassistant_api: true` (already included).
- `run.sh` starts with `#!/usr/bin/with-contenv sh`, which is what **loads that variable** into the environment. (If you edit `run.sh` by hand, don't remove `with-contenv` or discovery will stop seeing the token.)

Only when testing the add-on **outside** HAOS will you need to fill `base_url` and `ha_token` (a long-lived access token of your user).

---

## 7. Add-on API

The server listens on port `8099`. Endpoints:

| Method | Path | For |
|---|---|---|
| `GET` | `/paneles` | Lists HA dashboards. |
| `GET` | `/tvs` | Finds TVs on the network (SSDP). |
| `POST` | `/proyectar` | Casts. JSON body: `{"tv","panel","ruta"}` (`ruta` optional: `auto`/`webos`/`dlna`). |
| `POST` | `/parar` | Turns off/stops. JSON body: `{"tv"}`. |

Example with `curl` (from the local network):

```bash
curl -X POST http://192.168.1.50:8099/proyectar \
  -H "content-type: application/json" \
  -d '{"tv":"Living room","panel":"Main"}'
```

---

## 8. Automations

Define `rest_command` in your `configuration.yaml`:

```yaml
rest_command:
  cast_living:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Living room","panel":"Main"}'
  stop_living:
    url: "http://localhost:8099/parar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Living room"}'
```

And use them in automations, e.g. cast when you get home and turn off at night:

```yaml
automation:
  - alias: Panel on the TV when arriving home
    trigger:
      - platform: state
        entity_id: person.ana
        to: "home"
    action:
      - service: rest_command.cast_living

  - alias: Turn off the panel at night
    trigger:
      - platform: time
        at: "01:30:00"
    action:
      - service: rest_command.stop_living
```

> The names (`Living room`, `person.ana`) and the IP are examples: use your own.

---

## 9. Network

The add-on uses the **host network** (`host_network: true`) to:
- find the TV via **SSDP**,
- send it video over **DLNA**,
- turn it on with **Wake-on-LAN**.

Make sure Home Assistant and the TV are on the **same network** (same segment), or SSDP discovery won't see it.
