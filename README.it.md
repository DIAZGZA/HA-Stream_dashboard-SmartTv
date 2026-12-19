<div align="center">

<img src="logo.png" alt="Streaming dashboard panel" width="540">

# 📺 Streaming dashboard panel · for Home Assistant

Trasmetti una dashboard di Home Assistant sulla tua Smart TV: nel **browser della TV LG (webOS)**, nitida e interattiva, o via **DLNA** su qualsiasi TV.

[🇪🇸 Español](README.md) · [🇬🇧 English](README.en.md) · [🇫🇷 Français](README.fr.md) · **🇮🇹 Italiano** · [🇩🇪 Deutsch](README.de.md) · [🇵🇹 Português](README.pt.md)


[![Apri la tua istanza di Home Assistant e aggiungi questo repository di componenti.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-Stream_dashboard-SmartTv)
[![Abrir en HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DIAZGZA&repository=HA-Stream_dashboard-SmartTv&category=integration)

</div>

## Cosa fa

Quando lo avvii, accende la TV (Wake-on-LAN) e mostra la dashboard scelta:

- **Via webOS (TV LG):** apre la dashboard nel browser della TV tramite il protocollo SSAP. Nitida, interattiva e leggera per la CPU. La prima volta la TV chiede il permesso a schermo; la chiave viene salvata e non chiede più.
- **Via DLNA (qualsiasi TV):** disegna la dashboard su uno schermo nascosto e la invia come video. Non interattiva.
- **`auto`:** prova prima webOS e, se fallisce, passa a DLNA.

## Installazione

1. In Home Assistant: **Impostazioni → Componenti aggiuntivi → Store → ⋮ → Repository**.
2. Incolla questo indirizzo:
   ```
   https://github.com/DIAZGZA/HA-Stream_dashboard-SmartTv
   ```
3. Installa **Streaming dashboard panel**, configuralo (vedi sotto) e avvialo.


> Puoi anche usare il pulsante **«Aggiungi al mio Home Assistant»** qui sopra.

## Due modi di usarlo

- **Componente aggiuntivo:** trasmette sulla TV LG (webOS) **o via DLNA** su qualsiasi TV, con una pagina propria per trovare pannelli e TV. È ciò che installi sopra.
- **Integrazione (HACS):** la configuri da *Impostazioni → Dispositivi e servizi* con **`config_flow`**: scopre la tua TV LG, scegli il **pannello da un elenco** e crea i pulsanti «Trasmetti pannello» / «Spegni» e un servizio per le automazioni. Esegue la via webOS in modo nativo, senza token. Installala aggiungendo questo repository a **HACS** (pulsante HACS sopra) o copiando `custom_components/streaming_dashboard_panel` nella tua `config/custom_components`.

## Configurazione

```yaml
base_url: "http://homeassistant.local:8123"  # il tuo Home Assistant
paneles:
  - nombre: "Principale"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Soggiorno"
    host: "192.168.1.50"       # IP della tua TV
    mac: "AA:BB:CC:DD:EE:FF"    # per accenderla con Wake-on-LAN
    ruta_preferida: "auto"      # auto | webos | dlna
```

> I valori sono di esempio: metti l'IP e il MAC della tua TV.

## Uso

Apri il pannello del componente (icona **Proyector** nella barra laterale) e tocca la dashboard che vuoi su ogni TV, oppure chiamalo da un'automazione:

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Soggiorno","panel":"Principale"}'
```

Documentazione completa: [DOCS.it.md](proyector_paneles/DOCS.it.md).

## Crediti

Fatto da **DIAZGZA**. Per Home Assistant.
