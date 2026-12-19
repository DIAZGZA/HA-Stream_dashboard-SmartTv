# Fehlerbehebung

[🇪🇸 Español](solucion-de-errores.md) · [🇬🇧 English](solucion-de-errores.en.md) · [🇫🇷 Français](solucion-de-errores.fr.md) · [🇮🇹 Italiano](solucion-de-errores.it.md) · **🇩🇪 Deutsch** · [🇵🇹 Português](solucion-de-errores.pt.md)

Häufige Probleme mit **Streaming dashboard panel** und wie man sie löst. Für das Detail jeder Option siehe **[Erweiterte Konfiguration](configuracion-avanzada.de.md)**.

## Wo man den Fehler sieht

**Einstellungen → Add-ons → Streaming dashboard panel → Tab „Protokoll"**. Dort erscheinen die Warn-/Fehlerzeilen. Kopiere die letzten, wenn du um Hilfe bittest.

---

## „HA-Dashboards suchen" listet nichts

Im Protokoll siehst du eine davon:

- **`no hay token del Supervisor`** → das Add-on sieht `SUPERVISOR_TOKEN` nicht. Fast immer, weil `run.sh` **nicht** mit `#!/usr/bin/with-contenv sh` beginnt. Mit einfachem `#!/bin/sh` lädt s6 die Supervisor-Variablen nicht. Lösung: nimm das mitgelieferte `run.sh` (schon korrigiert) und **Neu erstellen** (⋮ → Neu erstellen).
- **`Server disconnected`** → verbunden mit dem HA-Websocket, aber die Authentifizierung schlug fehl (leerer/ungültiger Token). Innerhalb von HAOS sollte das mit richtigem `run.sh` und `homeassistant_api: true` nicht passieren.
- **`Cannot connect to host ...`** → `base_url` zeigt auf etwas Unerreichbares. Innerhalb von HAOS lass `base_url`/`ha_token` wie sie sind (ungenutzt); das Add-on geht über den Supervisor-Proxy.
- **`got an unexpected keyword argument ...`** → Mischung aus Dateien verschiedener Versionen (manuell bearbeitet, nicht synchron). Stelle das Add-on wie geliefert wieder her und erstelle neu.

---

## Warnung: „build.yaml which is deprecated"

Seit Supervisor 2026.04 wird `BUILD_FROM` nicht mehr standardmäßig geliefert und `build.yaml` funktioniert nur als Notlösung mit Warnung. **Schon behoben**: das Basis-Image steht im `Dockerfile` (`ARG BUILD_FROM=ghcr.io/home-assistant/base:latest`) und es gibt kein `build.yaml`. Siehst du es noch, hast du eine alte Kopie: aktualisieren und neu erstellen.

---

## Installation/Neuerstellung dauert ewig oder schlägt fehl

Die erste Erstellung lädt **Chromium, Xvfb und ffmpeg** (für den DLNA-Weg) herunter, die groß sind. Es ist **normal**, dass es beim ersten Mal mehrere Minuten dauert. Schlägt es wegen Speicher fehl, gib Speicher auf dem Host frei und versuche es erneut.

---

## Der TV schaltet sich nicht ein

- Prüfe, ob die `mac` des TVs korrekt ist.
- Aktiviere **Netzwerk-Einschalten** am TV: bei LG **„LG Connect Apps" / „Mobile TV On"**.
- TV und Home Assistant müssen im **selben Netzwerk** sein. Das Magic Packet überquert Router/VLANs nicht ohne zusätzliche Einrichtung.

---

## Der Browser öffnet sich nicht am TV (webOS-Weg)

- Beim **ersten Mal** musst du die **Abfrage am TV-Bildschirm bestätigen** (mit der Fernbedienung). Sonst wird kein Schlüssel gespeichert.
- Prüfe, dass **„LG Connect Apps"** aktiviert ist.
- Hast du den TV gewechselt oder den Schlüssel zurückgesetzt, lösche `/data/claves.json` aus dem Add-on und übertrage erneut zum erneuten Koppeln.

---

## „TVs im Netzwerk suchen" findet den TV nicht

- SSDP sieht nur Geräte im **selben Netzwerksegment**. Ist dein TV in einem anderen VLAN/Subnetz, erscheint er nicht.
- Manche TVs brauchen etwas, um sich anzukündigen; versuche es nach dem Einschalten erneut.
- Auch ohne Erkennung kannst du ihn von Hand unter `tvs` mit `host` (IP) und `mac` hinzufügen.

---

## DLNA spielt nicht (schwarzer Bildschirm oder TV-Fehler)

- Viele LG-TVs **spielen HLS** über DLNA **nicht** ab. Bei LG nimm den **`webos`**-Weg (`ruta_preferida: "webos"`), der ohnehin besser ist.
- Der DLNA-Weg ist für TVs ohne steuerbaren Browser gedacht.

---

## Das Add-on startet nicht nach Bearbeiten von `run.sh`

Hast du `run.sh` unter Windows bearbeitet, wurde es evtl. mit **CRLF**-Zeilenenden gespeichert, was den Shebang `#!/usr/bin/with-contenv sh` bricht („not found"). Es muss **LF** sein. Das Repository enthält ein `.gitattributes`, das LF für `run.sh` erzwingt; bearbeitest du es von Hand, speichere es als LF.

---

## Die Integration meldet „Detected blocking call" (SSL)

Behoben in Version 2.1.1: der webOS-Client lädt keine Standardzertifikate mehr im Event Loop. Aktualisiere die Integration (HACS → aktualisieren oder den Ordner erneut kopieren) und starte Home Assistant neu.
