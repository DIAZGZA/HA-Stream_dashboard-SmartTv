# Configurazione avanzata

[🇪🇸 Español](configuracion-avanzada.md) · [🇬🇧 English](configuracion-avanzada.en.md) · [🇫🇷 Français](configuracion-avanzada.fr.md) · **🇮🇹 Italiano** · [🇩🇪 Deutsch](configuracion-avanzada.de.md) · [🇵🇹 Português](configuracion-avanzada.pt.md)

Guida completa di **Streaming dashboard panel**: tutte le opzioni, come ottenere il percorso di un pannello, le due vie di trasmissione, l'API del componente e esempi di automazione.

> Qualcosa non funziona? Vedi **[Risoluzione dei problemi](solucion-de-errores.it.md)**.

---

## 1. Opzioni

```yaml
base_url: "http://homeassistant.local:8123"
ha_token: ""            # vuoto dentro HAOS (vedi sotto)
paneles:
  - nombre: "Principale"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Soggiorno"
    host: "192.168.1.50"
    mac: "AA:BB:CC:DD:EE:FF"
    ruta_preferida: "auto"
```

| Opzione | Cos'è |
|---|---|
| `base_url` | Indirizzo del tuo Home Assistant. Usato solo per le prove fuori da HAOS; dentro HAOS il componente parla con il core tramite il proxy del Supervisor. |
| `ha_token` | **Lascialo vuoto.** Non serve dentro HAOS: si usa il token automatico del Supervisor. Riempilo solo se provi il componente fuori da HAOS (vedi §6). |
| `paneles` | Elenco di pannelli. Ognuno con `nombre` (nome mostrato) e `ruta` (la parte dell'URL, vedi §2). |
| `tvs` | Elenco di TV. Ognuna con `nombre`, `host` (IP), `mac` (opzionale, per l'accensione) e `ruta_preferida`. |
| `ruta_preferida` | `auto` (prova webOS poi DLNA), `webos` (solo browser della TV) o `dlna` (solo video). |

---

## 2. Come ottenere la « ruta » di un pannello

La `ruta` è ciò che viene **dopo** l'indirizzo del tuo Home Assistant.

- Apri la dashboard nel browser e guarda la barra degli indirizzi:
  `http://homeassistant.local:8123/lovelace-tv/0`
  → il percorso è **`/lovelace-tv/0`**.
- `lovelace-tv` è l'*url_path* della dashboard; `0` è la **vista** (prima scheda). La seconda sarebbe `/lovelace-tv/1`, ecc. Valgono anche le viste con nome: `/lovelace-tv/energia`.
- Il pannello predefinito (« Panoramica ») è **`/lovelace`**.

Il pulsante **Cerca pannelli di HA** nella pagina del componente li elenca già risolti, così non devi scrivere il percorso a mano.

---

## 3. Via webOS (TV LG) — consigliata

Apre il pannello nel **browser della TV** tramite il protocollo **SSAP** (lo stesso dell'app telecomando LG). Nitido, interattivo e leggero per la CPU.

- **Primo uso:** la TV mostra una richiesta di permesso a schermo. Accettala con il telecomando. La chiave viene salvata in `/data/claves.json` e la TV **non chiede più**.
- **Requisito TV:** attiva **«LG Connect Apps»** / **«Mobile TV On»** (secondo il modello) per l'accensione e il controllo in rete.
- Porte SSAP: `3000` (ws) e `3001` (wss). Il componente prova entrambe.

---

## 4. Via DLNA — qualsiasi TV

Disegna il pannello su uno **schermo nascosto** (Xvfb + Chromium) e lo invia come **video** (ffmpeg → HLS) servito dal componente. Non interattivo e più pesante.

> ⚠️ **Nota:** molti lettori DLNA di LG **non riproducono l'HLS** per questa via. Se la tua TV è una LG, usa la via **webOS**. DLNA è il piano B per TV senza browser controllabile.

---

## 5. Accensione con Wake-on-LAN

Se indichi il `mac` della TV, il componente invia un «pacchetto magico» per accenderla prima di trasmettere. L'accensione in rete dev'essere attiva (su LG, la stessa opzione «LG Connect Apps» / «Mobile TV On»).

---

## 6. Serve un token? No

Dentro Home Assistant OS, il Supervisor inietta automaticamente la variabile `SUPERVISOR_TOKEN` e il componente parla con il core su `ws://supervisor/core/websocket`. Perché funzioni:

- `config.yaml` dichiara `homeassistant_api: true` (già incluso).
- `run.sh` inizia con `#!/usr/bin/with-contenv sh`, che è ciò che **carica quella variabile** nell'ambiente. (Se modifichi `run.sh` a mano, non togliere `with-contenv` o la scoperta non vedrà più il token.)

Solo per provare il componente **fuori** da HAOS dovrai riempire `base_url` e `ha_token` (un token di accesso di lunga durata del tuo utente).

---

## 7. API del componente

Il server ascolta sulla porta `8099`. Endpoint:

| Metodo | Percorso | Per |
|---|---|---|
| `GET` | `/paneles` | Elenca le dashboard di HA. |
| `GET` | `/tvs` | Cerca TV in rete (SSDP). |
| `POST` | `/proyectar` | Trasmette. Corpo JSON: `{"tv","panel","ruta"}` (`ruta` opzionale: `auto`/`webos`/`dlna`). |
| `POST` | `/parar` | Spegne/ferma. Corpo JSON: `{"tv"}`. |

Esempio con `curl` (dalla rete locale):

```bash
curl -X POST http://192.168.1.50:8099/proyectar \
  -H "content-type: application/json" \
  -d '{"tv":"Soggiorno","panel":"Principale"}'
```

---

## 8. Automazioni

Definisci `rest_command` nel tuo `configuration.yaml`:

```yaml
rest_command:
  trasmetti_soggiorno:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Soggiorno","panel":"Principale"}'
  spegni_soggiorno:
    url: "http://localhost:8099/parar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Soggiorno"}'
```

E usali, es. trasmettere al rientro e spegnere di notte:

```yaml
automation:
  - alias: Pannello sulla TV al rientro
    trigger:
      - platform: state
        entity_id: person.ana
        to: "home"
    action:
      - service: rest_command.trasmetti_soggiorno

  - alias: Spegni il pannello di notte
    trigger:
      - platform: time
        at: "01:30:00"
    action:
      - service: rest_command.spegni_soggiorno
```

> I nomi (`Soggiorno`, `person.ana`) e l'IP sono esempi: metti i tuoi.

---

## 9. Rete

Il componente usa la **rete dell'host** (`host_network: true`) per:
- cercare la TV via **SSDP**,
- inviarle il video in **DLNA**,
- accenderla con **Wake-on-LAN**.

Assicurati che Home Assistant e la TV siano sulla **stessa rete** (stesso segmento), o la scoperta SSDP non la vedrà.
