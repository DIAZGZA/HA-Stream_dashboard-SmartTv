# Cambios

## 2.0.14
- Arreglo de arranque: la ruta `/hls` registraba HEAD dos veces y el add-on no
  iniciaba (`method HEAD is already registered`). `web.get` ya atiende HEAD.

## 2.0.13
- **DLNA ahora usa MPEG-TS en vez de HLS.** Los reproductores DLNA de LG (webOS)
  aceptan el stream pero daban `Play falló: HTTP 500` con HLS. Ahora el panel se
  envía como **MPEG-TS progresivo** (con audio silencioso, que algunas TVs exigen)
  servido en streaming, con **metadatos DIDL-Lite y `protocolInfo`** en el
  `SetAVTransportURI` y las **cabeceras DLNA** (`contentFeatures`/`transferMode`).
- El error del `Play` ahora incluye el **código de error UPnP** real, para
  diagnosticar si una TV concreta sigue sin reproducir.

## 2.0.12
- **Vía DLNA (vídeo) con sesión iniciada.** Pensada para TVs cuyo navegador es
  demasiado viejo para el frontend de Home Assistant (p. ej. LG webOS, que muestra
  «this browser is no longer supported»). El Chromium oculto del servidor ya no se
  queda en la pantalla de login: si rellenas `ha_token` (token de larga duración),
  el complemento inyecta la sesión por CDP antes de grabar, así la TV ve el **panel**
  y no el login. No hace falta tocar la configuración de Home Assistant.
- **Aviso claro si `base_url` no responde** antes de proyectar (la causa típica es
  poner `:8123` en una URL HTTPS tras un proxy, cuando debe ir sin puerto / `:443`).
- Chromium se localiza como `chromium` o `chromium-browser` (según la imagen).

## 2.0.11
- Arregla la URL que se abre en la TV: con `base_url` vacío se abría `http://energy`
  (solo la ruta). Ahora, si `base_url` está vacío, el complemento pregunta a Home
  Assistant su propia dirección (`get_config` → internal/external URL) y la
  antepone, así la TV abre `http://.../energy` completo. También puedes fijar
  `base_url` a mano para forzar la URL que abre la TV.

## 2.0.10
- **Emparejamiento con la TV LG arreglado («403 User denied access»):** se usa el
  manifiesto SSAP estándar (appId `com.lge.test` con su firma), el que aceptan las
  TV LG. El manifiesto propio sin firma provocaba el rechazo.
- Si la TV rechaza una clave guardada (p. ej. tras este cambio), el cliente la
  descarta y vuelve a pedir permiso de cero.
- Corrige la fuga «Unclosed client session» cuando el emparejamiento se rechazaba.

## 2.0.9
- `base_url` se declara como texto (`str?`) en vez de `url?`: ahora el esquema
  acepta de verdad dejarlo **vacío**. Con `url?` seguía rechazando la cadena
  vacía («expected a URL»). base_url solo se usa como plan B.

## 2.0.8
- `base_url` pasa a ser opcional en el esquema: ya se puede **dejar vacío** dentro
  de HAOS (antes el addon no dejaba guardar con «expected a URL»). El valor por
  defecto también queda vacío.

## 2.0.7
- Reintentos más pacientes al buscar paneles (hasta ~25 s con espera creciente),
  para aguantar el minuto que tarda Home Assistant en arrancar tras reconstruir
  o reiniciar, en vez de rendirse a los pocos segundos.

## 2.0.6
- Arregla «Server disconnected» cuando se había rellenado `ha_token`: dentro de
  HAOS ahora se usa SIEMPRE primero el proxy del Supervisor (fiable) y la
  conexión directa `base_url`+`ha_token` queda solo como plan B. Antes, al poner
  `ha_token`, el addon intentaba una conexión directa que el HA detrás de SSL
  rechazaba.
- El error ahora indica en qué paso falla (al conectar / autenticar / token
  rechazado / pidiendo los paneles), para diagnosticar mejor.

## 2.0.5
- «Buscar paneles de HA» ahora **reintenta** si el núcleo de Home Assistant aún
  está arrancando (tras reconstruir o reiniciar el proxy del Supervisor corta la
  conexión y se veía «Server disconnected»); si no lo consigue, muestra un mensaje
  claro pidiendo esperar a que arranque, en vez del error técnico.

## 2.0.4
- «Buscar paneles de HA» ahora lista **todos** los paneles de la barra lateral
  (Energía, Mapa, Registro, Historial… además de tus dashboards), usando
  `get_panels` en vez de solo los dashboards de Lovelace.

## 2.0.3
- Cliente webOS: no cargar los certificados TLS por defecto (evita una llamada
  bloqueante en el event loop; mismo arreglo que la integración 2.1.1).

## 2.0.2
- **Botones de instalación en un clic** (badges «Añadir a mi Home Assistant») en
  el README, para añadir el repositorio de complementos sin copiar la URL.

## 2.0.1
- **Nombre y marca:** el complemento pasa a llamarse **Streaming dashboard panel**.
  Nuevo **logo e icono** (escaparate con una TV webOS mostrando un panel de
  energía de Home Assistant).
- **Arreglado el descubrimiento de paneles.** El addon no veía el
  `SUPERVISOR_TOKEN` porque `run.sh` no usaba `with-contenv`; ahora sí, así que
  «Buscar paneles de HA» funciona sin ningún token manual.
- La página del addon busca tus **paneles de Home Assistant** y las **TVs de la
  red** y te deja elegir de una lista (token automático del Supervisor,
  `homeassistant_api: true`).
- **`build.yaml` retirado**: la imagen base va ahora en el Dockerfile
  (`ARG BUILD_FROM=ghcr.io/home-assistant/base:latest`), como pide Supervisor
  2026.04. Se acabó el aviso de deprecación.
- `ha_token` queda solo como opción para pruebas fuera de HAOS.

## 0.1.0
- Primera versión: proyecta un panel en la TV LG (navegador webOS) o por DLNA,
  con encendido por Wake-on-LAN y vuelta atrás automática (`auto`).
