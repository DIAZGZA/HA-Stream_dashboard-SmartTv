# Configuración avanzada

**🇪🇸 Español** · [🇬🇧 English](configuracion-avanzada.en.md) · [🇫🇷 Français](configuracion-avanzada.fr.md) · [🇮🇹 Italiano](configuracion-avanzada.it.md) · [🇩🇪 Deutsch](configuracion-avanzada.de.md) · [🇵🇹 Português](configuracion-avanzada.pt.md)

Guía completa de **Streaming dashboard panel**: todas las opciones, cómo sacar la ruta de un panel, las dos rutas de proyección, la API del complemento y ejemplos de automatización.

> ¿Algo no funciona? Mira **[Solución de errores](solucion-de-errores.md)**.

---

## 1. Opciones

```yaml
base_url: "http://homeassistant.local:8123"
ha_token: ""            # vacío dentro de HAOS (ver más abajo)
paneles:
  - nombre: "Principal"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Salón"
    host: "192.168.1.50"
    mac: "AA:BB:CC:DD:EE:FF"
    ruta_preferida: "auto"
```

| Opción | Qué es |
|---|---|
| `base_url` | Dirección de tu Home Assistant. Solo se usa para pruebas fuera de HAOS; dentro de HAOS el complemento habla con el núcleo por el proxy del Supervisor. |
| `ha_token` | **Déjalo vacío.** Dentro de HAOS no hace falta: se usa el token automático del Supervisor. Solo se rellena si pruebas el complemento fuera de HAOS (ver §6). |
| `paneles` | Lista de paneles. Cada uno con `nombre` (el que ves) y `ruta` (la parte de la URL, ver §2). |
| `tvs` | Lista de televisores. Cada uno con `nombre`, `host` (IP), `mac` (opcional, para encenderla) y `ruta_preferida`. |
| `ruta_preferida` | `auto` (intenta webOS y, si falla, DLNA), `webos` (solo navegador de la TV) o `dlna` (solo vídeo). |

---

## 2. Cómo sacar la «ruta» de un panel

La `ruta` es lo que va **después** de tu dirección de Home Assistant.

- Abre el dashboard en el navegador y mira la barra de direcciones:
  `http://homeassistant.local:8123/lovelace-tv/0`
  → la ruta es **`/lovelace-tv/0`**.
- `lovelace-tv` es el *url_path* del dashboard; el `0` es la **vista** (primera pestaña). La segunda sería `/lovelace-tv/1`, etc. También valen vistas con nombre: `/lovelace-tv/energia`.
- El panel por defecto («Vista general») es **`/lovelace`**.

El botón **Buscar paneles de HA** de la página del complemento te lista los dashboards ya resueltos, para que no tengas que escribir la ruta a mano.

---

## 3. Ruta webOS (TV LG) — recomendada

Abre el panel en el **navegador de la propia TV** por el protocolo **SSAP** (el mismo que usa la app de mando de LG). Es nítido, interactivo y gasta poca CPU.

- **Primer uso:** la TV muestra en pantalla un aviso pidiendo permiso. Acéptalo con el mando. La clave se guarda en `/data/claves.json` dentro del complemento y **no vuelve a preguntar**.
- **Requisito en la TV:** activa **«LG Connect Apps»** / **«Mobile TV On»** (según modelo) para permitir el encendido y el control por red. Suele estar en *Ajustes → General → Dispositivos externos* o *Ajustes → Conexión*.
- Puertos SSAP: `3000` (ws) y `3001` (wss). El complemento prueba los dos.

---

## 4. Ruta DLNA — cualquier TV

Dibuja el panel en una **pantalla oculta** (Xvfb + Chromium) y lo envía como **vídeo** (ffmpeg → HLS) que sirve el propio complemento. No es interactivo y gasta más CPU.

> ⚠️ **Aviso:** muchos reproductores DLNA de LG **no reproducen HLS** por esta vía. Si tu TV es LG, usa la ruta **webOS**. La ruta DLNA es el plan B para TVs sin navegador controlable.

---

## 5. Encendido con Wake-on-LAN

Si indicas la `mac` de la TV, el complemento le manda un «paquete mágico» para encenderla antes de proyectar. La TV debe tener activado el **encendido por red** (en LG, la misma opción «LG Connect Apps» / «Mobile TV On»).

---

## 6. ¿Hace falta un token? No

Dentro de Home Assistant OS, el Supervisor inyecta automáticamente la variable `SUPERVISOR_TOKEN` y el complemento habla con el núcleo por `ws://supervisor/core/websocket`. Para que funcione:

- `config.yaml` declara `homeassistant_api: true` (ya incluido).
- `run.sh` arranca con `#!/usr/bin/with-contenv sh`, que es lo que **carga esa variable** en el entorno. (Si editas `run.sh` a mano, no le quites el `with-contenv` o el descubrimiento dejará de ver el token.)

Solo si pruebas el complemento **fuera** de HAOS tendrás que rellenar `base_url` y `ha_token` (un token de acceso de larga duración de tu usuario).

---

## 7. API del complemento

El servidor escucha en el puerto `8099`. Endpoints:

| Método | Ruta | Para qué |
|---|---|---|
| `GET` | `/paneles` | Lista los dashboards de HA. |
| `GET` | `/tvs` | Busca TVs en la red (SSDP). |
| `POST` | `/proyectar` | Proyecta. Cuerpo JSON: `{"tv","panel","ruta"}` (`ruta` opcional: `auto`/`webos`/`dlna`). |
| `POST` | `/parar` | Apaga/para. Cuerpo JSON: `{"tv"}`. |

Ejemplo con `curl` (desde la red local):

```bash
curl -X POST http://192.168.1.50:8099/proyectar \
  -H "content-type: application/json" \
  -d '{"tv":"Salón","panel":"Principal"}'
```

---

## 8. Automatizaciones

Define `rest_command` en tu `configuration.yaml`:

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

Y úsalos en automatizaciones, por ejemplo proyectar al llegar a casa y apagar de madrugada:

```yaml
automation:
  - alias: Panel en la TV al llegar a casa
    trigger:
      - platform: state
        entity_id: person.ana
        to: "home"
    action:
      - service: rest_command.proyectar_salon

  - alias: Apagar el panel de madrugada
    trigger:
      - platform: time
        at: "01:30:00"
    action:
      - service: rest_command.apagar_salon
```

> Los nombres (`Salón`, `person.ana`) y la IP son de ejemplo: pon los tuyos.

---

## 9. Red

El complemento usa la **red del anfitrión** (`host_network: true`) para:
- buscar la TV por **SSDP**,
- enviarle el vídeo por **DLNA**,
- encenderla con **Wake-on-LAN**.

Asegúrate de que Home Assistant y la TV están en la **misma red** (mismo segmento), o el descubrimiento SSDP no la verá.
