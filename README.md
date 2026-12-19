<div align="center">

<img src="logo.png" alt="Streaming dashboard panel" width="540">

# 📺 Streaming dashboard panel · for Home Assistant

Proyecta un panel de Home Assistant en tu Smart TV: en el **navegador de la TV LG (webOS)**, nítido e interactivo, o por **DLNA** en cualquier TV.

**🇪🇸 Español** · [🇬🇧 English](README.en.md) · [🇫🇷 Français](README.fr.md) · [🇮🇹 Italiano](README.it.md) · [🇩🇪 Deutsch](README.de.md) · [🇵🇹 Português](README.pt.md)


[![Abrir tu instancia de Home Assistant y añadir este repositorio de complementos.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-Stream_dashboard-SmartTv)
[![Abrir en HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DIAZGZA&repository=HA-Stream_dashboard-SmartTv&category=integration)

</div>

## Qué hace

Cuando lo lanzas, enciende la TV (Wake-on-LAN) y muestra el panel que elijas:

- **Ruta webOS (TV LG):** abre el panel en el navegador de la propia TV por su protocolo SSAP. Nítido, interactivo y gasta poca CPU. La primera vez la TV pide permiso en pantalla; luego se guarda la clave y ya no vuelve a preguntar.
- **Ruta DLNA (cualquier TV):** dibuja el panel en una pantalla oculta y lo envía como vídeo. No es interactivo.
- **`auto`:** intenta primero webOS y, si falla, cae a DLNA.

## Instalación

1. En Home Assistant: **Ajustes → Complementos → Tienda de complementos → ⋮ → Repositorios**.
2. Pega esta dirección:
   ```
   https://github.com/DIAZGZA/HA-Stream_dashboard-SmartTv
   ```
3. Instala **Streaming dashboard panel**, configúralo (ver abajo) y arráncalo.

> También puedes usar el botón **«Añadir a mi Home Assistant»** de arriba.

## Dos formas de usarlo

- **Complemento (addon):** proyecta en la TV LG (webOS) **o por DLNA** en cualquier TV, con su propia página para buscar paneles y TVs. Es lo que instalas arriba.
- **Integración (HACS):** la configuras desde *Ajustes → Dispositivos y servicios* con **`config_flow`**: descubre tu TV LG, eliges el **panel de una lista** y crea botones «Proyectar panel» / «Apagar» y un servicio para automatizar. Hace la ruta webOS de forma nativa, sin tokens. Instálala añadiendo este repositorio a **HACS** (botón HACS de arriba) o copiando `custom_components/streaming_dashboard_panel` en tu `config/custom_components`.

## Configuración

```yaml
base_url: "http://homeassistant.local:8123"
paneles:
  - nombre: "Principal"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Salón"
    host: "192.168.1.50"       # IP de tu TV
    mac: "AA:BB:CC:DD:EE:FF"    # para encenderla con Wake-on-LAN
    ruta_preferida: "auto"      # auto | webos | dlna
```

> Los valores son de ejemplo: pon la IP y la MAC de tu propia TV.

## Uso

Abre el panel del addon (icono **Proyector** en la barra lateral) y pulsa el panel que quieras en cada TV, o llámalo desde una automatización:

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salón","panel":"Principal"}'
```

## Documentación

- **[Configuración avanzada](docs/configuracion-avanzada.md)** — todas las opciones, rutas de paneles, las dos vías (webOS/DLNA), API y automatizaciones.
- **[Solución de errores](docs/solucion-de-errores.md)** — qué hacer cuando algo falla.
- [Índice de documentación](DOCS.md) · [Doc del complemento](proyector_paneles/DOCS.md).

## Créditos

Hecho por **DIAZGZA**. Para Home Assistant.
