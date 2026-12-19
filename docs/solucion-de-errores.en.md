# Troubleshooting

[🇪🇸 Español](solucion-de-errores.md) · **🇬🇧 English** · [🇫🇷 Français](solucion-de-errores.fr.md) · [🇮🇹 Italiano](solucion-de-errores.it.md) · [🇩🇪 Deutsch](solucion-de-errores.de.md) · [🇵🇹 Português](solucion-de-errores.pt.md)

Common problems with **Streaming dashboard panel** and how to fix them. For the detail of each option, see **[Advanced configuration](configuracion-avanzada.en.md)**.

## Where to see the error

**Settings → Add-ons → Streaming dashboard panel → “Log” tab**. The warning/error lines appear there. Copy the last ones if you ask for help.

---

## “Find HA panels” lists nothing

In the log you'll see one of these:

- **`no hay token del Supervisor`** → the add-on doesn't see `SUPERVISOR_TOKEN`. Almost always because `run.sh` does **not** start with `#!/usr/bin/with-contenv sh`. With a plain `#!/bin/sh`, s6 doesn't load the Supervisor variables. Fix: use the `run.sh` shipped with the add-on (already fixed) and **Rebuild** (⋮ → Rebuild).
- **`Server disconnected`** → it connected to the HA websocket but authentication failed (empty/invalid token). Inside HAOS it shouldn't happen with the correct `run.sh` and `homeassistant_api: true`.
- **`Cannot connect to host ...`** → `base_url` points somewhere unreachable. Inside HAOS leave `base_url`/`ha_token` as they are (unused); the add-on goes through the Supervisor proxy.
- **`got an unexpected keyword argument ...`** → mix of files from different versions (you edited by hand and it got out of sync). Restore the add-on as shipped and rebuild.

---

## Warning: “build.yaml which is deprecated”

Since Supervisor 2026.04, `BUILD_FROM` is no longer provided by default and `build.yaml` only works as a shim with a warning. **Already fixed**: the base image is in the `Dockerfile` (`ARG BUILD_FROM=ghcr.io/home-assistant/base:latest`) and there is no `build.yaml`. If you still see it, you have an old copy: update and rebuild.

---

## Installation/rebuild takes forever or fails

The first build downloads **Chromium, Xvfb and ffmpeg** (for the DLNA route), which are large. It is **normal** for the first build to take several minutes. If it fails for space, free space on the host and retry.

---

## The TV won't turn on

- Check the TV's `mac` is correct.
- Enable **network power-on** on the TV: on LG, **“LG Connect Apps” / “Mobile TV On”**.
- The TV and Home Assistant must be on the **same network**. The magic packet doesn't cross routers/VLANs without extra setup.

---

## The browser doesn't open on the TV (webOS route)

- The **first time** you must **accept the prompt on the TV screen** (with the remote). Otherwise no key is stored.
- Check **“LG Connect Apps”** is enabled.
- If you changed the TV or reset its key, delete `/data/claves.json` from the add-on and cast again to re-pair.

---

## “Find TVs on the network” doesn't find the TV

- SSDP only sees devices on the **same network segment**. If your TV is on another VLAN/subnet, it won't show up.
- Some TVs take a while to announce themselves; try again after turning it on.
- Even without discovery, you can add it by hand under `tvs` with its `host` (IP) and `mac`.

---

## DLNA won't play (black screen or TV error)

- Many LG TVs **don't play HLS** over DLNA. On LG use the **`webos`** route (`ruta_preferida: "webos"`), which is better anyway.
- The DLNA route is meant for TVs without a controllable browser.

---

## The add-on won't start after editing `run.sh`

If you edited `run.sh` on Windows, it may have been saved with **CRLF** line endings, which breaks the `#!/usr/bin/with-contenv sh` shebang (“not found”). It must be **LF**. The repository includes a `.gitattributes` that forces LF on `run.sh`; if you edit it by hand, save it as LF.

---

## The integration logs “Detected blocking call” (SSL)

Fixed in version 2.1.1: the webOS client no longer loads default certificates in the event loop. Update the integration (HACS → update, or copy the folder again) and restart Home Assistant.
