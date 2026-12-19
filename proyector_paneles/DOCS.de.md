# Streaming dashboard panel

[🇪🇸 Español](DOCS.md) · [🇬🇧 English](DOCS.en.md) · [🇫🇷 Français](DOCS.fr.md) · [🇮🇹 Italiano](DOCS.it.md) · **🇩🇪 Deutsch** · [🇵🇹 Português](DOCS.pt.md)

Übertrage ein Home-Assistant-Dashboard auf deinen Smart-TV. Zwei Wege: der Browser des LG-TVs (webOS) oder DLNA.

## Optionen

| Option | Was es ist |
|---|---|
| `base_url` | Adresse deines Home Assistant, z. B. `http://homeassistant.local:8123`. |
| `paneles` | Liste der Dashboards: je mit `nombre` (Name) und `ruta` (der URL-Teil, z. B. `/lovelace-tv/0`). |
| `tvs` | Liste der TVs: `nombre`, `host` (IP), `mac` (optional, für Wake-on-LAN) und `ruta_preferida` (`auto`, `webos` oder `dlna`). |

## Die zwei Wege

### webOS (LG-TV) — empfohlen
Öffnet das Dashboard im Browser des TVs über das SSAP-Protokoll (dasselbe wie die LG-Fernbedienungs-App). Scharf, interaktiv und sparsam mit der CPU.

- Beim **ersten Mal** zeigt der TV eine Berechtigungsabfrage: mit der Fernbedienung bestätigen. Der Schlüssel wird in `/data` gespeichert und es fragt nicht mehr.
- Der TV muss **„LG Connect Apps“ / „Mobile TV On“** für Einschalten und Netzwerksteuerung aktiviert haben.

### DLNA — jeder TV
Zeichnet das Dashboard auf einem versteckten Bildschirm (Xvfb + Chromium) und sendet es als Video (ffmpeg → HLS), das das Add-on selbst bereitstellt. Nicht interaktiv und CPU-lastiger.

> Hinweis: Manche LG-DLNA-Player spielen HLS auf diesem Weg nicht ab. Ist dein TV ein LG, nimm den webOS-Weg.

## Einschalten (Wake-on-LAN)
Wenn du die `mac` des TVs angibst, sendet das Add-on ein „Magic Packet“, um ihn vor dem Übertragen einzuschalten. Netzwerk-Einschalten muss aktiv sein.

## Aufruf aus einer Automatisierung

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

## Wenn etwas nicht geht
- **TV schaltet nicht ein:** prüfe die `mac` und dass Netzwerk-Einschalten aktiv ist.
- **Browser öffnet nicht:** bestätige die Berechtigungsabfrage am TV beim ersten Mal; prüfe, dass „LG Connect Apps“ an ist.
- **DLNA spielt nicht:** bei einem LG den `webos`-Weg nehmen.
