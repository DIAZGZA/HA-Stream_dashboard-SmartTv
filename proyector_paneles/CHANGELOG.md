# Cambios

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
