# Streaming dashboard panel

[🇪🇸 Español](DOCS.md) · [🇬🇧 English](DOCS.en.md) · [🇫🇷 Français](DOCS.fr.md) · **🇮🇹 Italiano** · [🇩🇪 Deutsch](DOCS.de.md) · [🇵🇹 Português](DOCS.pt.md)

Trasmetti una dashboard di Home Assistant sulla tua Smart TV. Due vie: il browser della TV LG (webOS) o DLNA.

## Opzioni

| Opzione | Cos'è |
|---|---|
| `base_url` | Indirizzo del tuo Home Assistant, es. `http://homeassistant.local:8123`. |
| `paneles` | Elenco di dashboard: ognuna con `nombre` (nome) e `ruta` (la parte dell'URL, es. `/lovelace-tv/0`). |
| `tvs` | Elenco di TV: `nombre`, `host` (IP), `mac` (opzionale, per Wake-on-LAN) e `ruta_preferida` (`auto`, `webos` o `dlna`). |

## Le due vie

### webOS (TV LG) — consigliata
Apre la dashboard nel browser della TV tramite il protocollo SSAP (lo stesso dell'app telecomando LG). Nitida, interattiva e leggera per la CPU.

- La **prima volta** la TV mostra una richiesta di permesso: accettala con il telecomando. La chiave viene salvata in `/data` e non chiede più.
- La TV deve avere **«LG Connect Apps» / «Mobile TV On»** attivo per l'accensione e il controllo in rete.

### DLNA — qualsiasi TV
Disegna la dashboard su uno schermo nascosto (Xvfb + Chromium) e la invia come video (ffmpeg → HLS) servito dal componente. Non interattiva e più pesante.

> Nota: alcuni lettori DLNA di LG non riproducono l'HLS per questa via. Se la tua TV è una LG, usa la via webOS.

## Accensione (Wake-on-LAN)
Se indichi il `mac` della TV, il componente invia un «pacchetto magico» per accenderla prima di trasmettere. L'accensione in rete deve essere attiva.

## Chiamarlo da un'automazione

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

## Se qualcosa non va
- **La TV non si accende:** controlla il `mac` e che l'accensione in rete sia attiva.
- **Non apre il browser:** accetta la richiesta di permesso sulla TV la prima volta; verifica che «LG Connect Apps» sia attivo.
- **DLNA non riproduce:** se è una LG, usa la via `webos`.
