# Erweiterte Konfiguration

[🇪🇸 Español](configuracion-avanzada.md) · [🇬🇧 English](configuracion-avanzada.en.md) · [🇫🇷 Français](configuracion-avanzada.fr.md) · [🇮🇹 Italiano](configuracion-avanzada.it.md) · **🇩🇪 Deutsch** · [🇵🇹 Português](configuracion-avanzada.pt.md)

Vollständige Anleitung für **Streaming dashboard panel**: alle Optionen, wie man den Pfad eines Dashboards bekommt, die zwei Übertragungswege, die Add-on-API und Automatisierungsbeispiele.

> Etwas geht nicht? Siehe **[Fehlerbehebung](solucion-de-errores.de.md)**.

---

## 1. Optionen

```yaml
base_url: "http://homeassistant.local:8123"
ha_token: ""            # leer innerhalb von HAOS (siehe unten)
paneles:
  - nombre: "Haupt"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Wohnzimmer"
    host: "192.168.1.50"
    mac: "AA:BB:CC:DD:EE:FF"
    ruta_preferida: "auto"
```

| Option | Was es ist |
|---|---|
| `base_url` | Adresse deines Home Assistant. Nur zum Testen außerhalb von HAOS; innerhalb von HAOS spricht das Add-on über den Supervisor-Proxy mit dem Core. |
| `ha_token` | **Leer lassen.** Innerhalb von HAOS nicht nötig: der automatische Supervisor-Token wird verwendet. Nur beim Testen außerhalb von HAOS ausfüllen (siehe §6). |
| `paneles` | Liste der Dashboards. Je mit `nombre` (angezeigter Name) und `ruta` (der URL-Teil, siehe §2). |
| `tvs` | Liste der TVs. Je mit `nombre`, `host` (IP), `mac` (optional, zum Einschalten) und `ruta_preferida`. |
| `ruta_preferida` | `auto` (erst webOS, dann DLNA), `webos` (nur TV-Browser) oder `dlna` (nur Video). |

---

## 2. Den « ruta » eines Dashboards ermitteln

Der `ruta` ist das, was **nach** deiner Home-Assistant-Adresse kommt.

- Öffne das Dashboard im Browser und sieh dir die Adressleiste an:
  `http://homeassistant.local:8123/lovelace-tv/0`
  → der Pfad ist **`/lovelace-tv/0`**.
- `lovelace-tv` ist der *url_path* des Dashboards; `0` ist die **Ansicht** (erster Tab). Die zweite wäre `/lovelace-tv/1` usw. Benannte Ansichten gehen auch: `/lovelace-tv/energie`.
- Das Standard-Dashboard („Übersicht") ist **`/lovelace`**.

Die Schaltfläche **HA-Dashboards suchen** auf der Add-on-Seite listet sie bereits aufgelöst, damit du den Pfad nicht von Hand eintippen musst.

---

## 3. webOS-Weg (LG-TV) — empfohlen

Öffnet das Dashboard im **Browser des TVs** über das **SSAP**-Protokoll (dasselbe wie die LG-Fernbedienungs-App). Scharf, interaktiv und sparsam mit der CPU.

- **Erste Nutzung:** der TV zeigt eine Berechtigungsabfrage auf dem Bildschirm. Bestätige sie mit der Fernbedienung. Der Schlüssel wird in `/data/claves.json` gespeichert und der TV **fragt nicht mehr**.
- **TV-Voraussetzung:** aktiviere **„LG Connect Apps"** / **„Mobile TV On"** (je nach Modell) für Einschalten und Netzwerksteuerung.
- SSAP-Ports: `3000` (ws) und `3001` (wss). Das Add-on probiert beide.

---

## 4. DLNA-Weg — jeder TV

Zeichnet das Dashboard auf einem **versteckten Bildschirm** (Xvfb + Chromium) und sendet es als **Video** (ffmpeg → HLS), das das Add-on selbst bereitstellt. Nicht interaktiv und CPU-lastiger.

> ⚠️ **Hinweis:** Viele LG-DLNA-Player **spielen HLS** auf diesem Weg **nicht** ab. Ist dein TV ein LG, nimm den **webOS**-Weg. DLNA ist der Plan B für TVs ohne steuerbaren Browser.

---

## 5. Einschalten mit Wake-on-LAN

Wenn du die `mac` des TVs angibst, sendet das Add-on vor dem Übertragen ein „Magic Packet" zum Einschalten. Netzwerk-Einschalten muss aktiv sein (bei LG dieselbe Option „LG Connect Apps" / „Mobile TV On").

---

## 6. Braucht man einen Token? Nein

Innerhalb von Home Assistant OS injiziert der Supervisor automatisch die Variable `SUPERVISOR_TOKEN` und das Add-on spricht mit dem Core unter `ws://supervisor/core/websocket`. Damit das klappt:

- `config.yaml` deklariert `homeassistant_api: true` (schon enthalten).
- `run.sh` beginnt mit `#!/usr/bin/with-contenv sh`, was diese Variable in die Umgebung **lädt**. (Wenn du `run.sh` von Hand änderst, entferne `with-contenv` nicht, sonst sieht die Erkennung den Token nicht mehr.)

Nur beim Testen des Add-ons **außerhalb** von HAOS musst du `base_url` und `ha_token` ausfüllen (ein langlebiger Zugriffstoken deines Benutzers).

---

## 7. Add-on-API

Der Server lauscht auf Port `8099`. Endpunkte:

| Methode | Pfad | Wofür |
|---|---|---|
| `GET` | `/paneles` | Listet HA-Dashboards. |
| `GET` | `/tvs` | Sucht TVs im Netzwerk (SSDP). |
| `POST` | `/proyectar` | Überträgt. JSON-Body: `{"tv","panel","ruta"}` (`ruta` optional: `auto`/`webos`/`dlna`). |
| `POST` | `/parar` | Schaltet aus/stoppt. JSON-Body: `{"tv"}`. |

Beispiel mit `curl` (aus dem lokalen Netz):

```bash
curl -X POST http://192.168.1.50:8099/proyectar \
  -H "content-type: application/json" \
  -d '{"tv":"Wohnzimmer","panel":"Haupt"}'
```

---

## 8. Automatisierungen

Definiere `rest_command` in deiner `configuration.yaml`:

```yaml
rest_command:
  uebertragen_wohnzimmer:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Wohnzimmer","panel":"Haupt"}'
  aus_wohnzimmer:
    url: "http://localhost:8099/parar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Wohnzimmer"}'
```

Und nutze sie, z. B. beim Heimkommen übertragen und nachts ausschalten:

```yaml
automation:
  - alias: Dashboard auf dem TV beim Heimkommen
    trigger:
      - platform: state
        entity_id: person.ana
        to: "home"
    action:
      - service: rest_command.uebertragen_wohnzimmer

  - alias: Dashboard nachts ausschalten
    trigger:
      - platform: time
        at: "01:30:00"
    action:
      - service: rest_command.aus_wohnzimmer
```

> Die Namen (`Wohnzimmer`, `person.ana`) und die IP sind Beispiele: nimm deine.

---

## 9. Netzwerk

Das Add-on nutzt das **Host-Netzwerk** (`host_network: true`), um:
- den TV per **SSDP** zu finden,
- ihm Video per **DLNA** zu senden,
- ihn mit **Wake-on-LAN** einzuschalten.

Stelle sicher, dass Home Assistant und der TV im **selben Netzwerk** (selbes Segment) sind, sonst sieht die SSDP-Erkennung ihn nicht.
