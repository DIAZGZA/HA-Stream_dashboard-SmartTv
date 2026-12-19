# Risoluzione dei problemi

[🇪🇸 Español](solucion-de-errores.md) · [🇬🇧 English](solucion-de-errores.en.md) · [🇫🇷 Français](solucion-de-errores.fr.md) · **🇮🇹 Italiano** · [🇩🇪 Deutsch](solucion-de-errores.de.md) · [🇵🇹 Português](solucion-de-errores.pt.md)

Problemi frequenti di **Streaming dashboard panel** e come risolverli. Per il dettaglio di ogni opzione, vedi **[Configurazione avanzata](configuracion-avanzada.it.md)**.

## Dove vedere l'errore

**Impostazioni → Componenti aggiuntivi → Streaming dashboard panel → scheda « Registro »**. Lì compaiono le righe di avviso/errore. Copia le ultime se chiedi aiuto.

---

## « Cerca pannelli di HA » non elenca nulla

Nel registro vedrai una di queste:

- **`no hay token del Supervisor`** → il componente non vede `SUPERVISOR_TOKEN`. Quasi sempre perché `run.sh` **non** inizia con `#!/usr/bin/with-contenv sh`. Con un semplice `#!/bin/sh`, s6 non carica le variabili del Supervisor. Soluzione: usa il `run.sh` fornito (già corretto) e **Ricostruisci** (⋮ → Ricostruisci).
- **`Server disconnected`** → si è connesso al websocket di HA ma l'autenticazione è fallita (token vuoto/non valido). Dentro HAOS non dovrebbe succedere con il `run.sh` giusto e `homeassistant_api: true`.
- **`Cannot connect to host ...`** → `base_url` punta a un indirizzo irraggiungibile. Dentro HAOS lascia `base_url`/`ha_token` come stanno (non usati); il componente passa per il proxy del Supervisor.
- **`got an unexpected keyword argument ...`** → mix di file di versioni diverse (modifica manuale non allineata). Ripristina il componente come fornito e ricostruisci.

---

## Avviso: « build.yaml which is deprecated »

Da Supervisor 2026.04, `BUILD_FROM` non viene più fornito di default e `build.yaml` funziona solo come ripiego con avviso. **Già risolto**: l'immagine base è nel `Dockerfile` (`ARG BUILD_FROM=ghcr.io/home-assistant/base:latest`) e non c'è `build.yaml`. Se lo vedi ancora, hai una copia vecchia: aggiorna e ricostruisci.

---

## L'installazione/ricostruzione è lentissima o fallisce

La prima build scarica **Chromium, Xvfb e ffmpeg** (per la via DLNA), che sono pesanti. È **normale** che la prima volta richieda diversi minuti. Se fallisce per spazio, libera spazio sull'host e riprova.

---

## La TV non si accende

- Controlla che il `mac` della TV sia corretto.
- Attiva l'**accensione in rete** sulla TV: su LG, **«LG Connect Apps» / «Mobile TV On»**.
- La TV e Home Assistant devono essere sulla **stessa rete**. Il pacchetto magico non attraversa router/VLAN senza configurazione.

---

## Il browser non si apre sulla TV (via webOS)

- La **prima volta** devi **accettare la richiesta sullo schermo della TV** (col telecomando). Altrimenti non viene salvata nessuna chiave.
- Verifica che **«LG Connect Apps»** sia attivo.
- Se hai cambiato TV o resettato la chiave, elimina `/data/claves.json` dal componente e ritrasmetti per ri-associare.

---

## « Cerca TV in rete » non trova la TV

- SSDP vede solo i dispositivi dello **stesso segmento di rete**. Se la tua TV è su un'altra VLAN/sottorete, non comparirà.
- Alcune TV ci mettono un po' ad annunciarsi; riprova dopo averla accesa.
- Anche senza scoperta, puoi aggiungerla a mano in `tvs` con il suo `host` (IP) e `mac`.

---

## DLNA non riproduce (schermo nero o errore sulla TV)

- Molte TV LG **non riproducono l'HLS** in DLNA. Su LG usa la via **`webos`** (`ruta_preferida: "webos"`), comunque migliore.
- La via DLNA è pensata per TV senza browser controllabile.

---

## Il componente non si avvia dopo aver modificato `run.sh`

Se hai modificato `run.sh` su Windows, potrebbe essere stato salvato con fine riga **CRLF**, che rompe lo shebang `#!/usr/bin/with-contenv sh` (« not found »). Deve essere in **LF**. Il repository include un `.gitattributes` che forza LF su `run.sh`; se lo modifichi a mano, salvalo in LF.

---

## L'integrazione registra « Detected blocking call » (SSL)

Corretto nella versione 2.1.1: il client webOS non carica più i certificati predefiniti nel event loop. Aggiorna l'integrazione (HACS → aggiorna, o ricopia la cartella) e riavvia Home Assistant.
