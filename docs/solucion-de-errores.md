# Solución de errores

**🇪🇸 Español** · [🇬🇧 English](solucion-de-errores.en.md) · [🇫🇷 Français](solucion-de-errores.fr.md) · [🇮🇹 Italiano](solucion-de-errores.it.md) · [🇩🇪 Deutsch](solucion-de-errores.de.md) · [🇵🇹 Português](solucion-de-errores.pt.md)

Problemas frecuentes de **Streaming dashboard panel** y cómo resolverlos. Para el detalle de cada opción, mira **[Configuración avanzada](configuracion-avanzada.md)**.

## Dónde ver el error

**Ajustes → Complementos → Streaming dashboard panel → pestaña «Registro» (Log)**. Ahí salen las líneas de aviso/error. Copia las últimas si pides ayuda.

---

## «Buscar paneles de HA» no lista nada

En el log verás una de estas:

- **`no hay token del Supervisor`** → el complemento no ve `SUPERVISOR_TOKEN`. Casi siempre es porque `run.sh` **no** empieza por `#!/usr/bin/with-contenv sh`. Con `#!/bin/sh` a secas, s6 no carga las variables del Supervisor. Solución: usa el `run.sh` que trae el complemento (ya corregido) y **reconstruye** (⋮ → Reconstruir).
- **`Server disconnected`** → se conectó al websocket de HA pero la autenticación falló (token vacío/!= válido). Dentro de HAOS no debería pasar con el `run.sh` correcto y `homeassistant_api: true`. Si lo fuerzas con `base_url`/`ha_token` para pruebas, revisa que el token sea válido.
- **`Cannot connect to host ...`** → la `base_url` apunta a un sitio que no responde. Dentro de HAOS deja `base_url`/`ha_token` como están (no se usan); el complemento va por el proxy del Supervisor.
- **`got an unexpected keyword argument ...`** → mezcla de archivos de versiones distintas (editaste a mano y quedó descuadrado). Vuelve a dejar el complemento tal cual viene y reconstruye.

---

## Aviso: «build.yaml which is deprecated»

```
App ... uses build.yaml which is deprecated. Move build parameters into the Dockerfile directly.
```

Desde Supervisor 2026.04 ya no se pasa `BUILD_FROM` por defecto y `build.yaml` solo funciona como parche con aviso. **Ya está resuelto**: la imagen base va en el `Dockerfile` (`ARG BUILD_FROM=ghcr.io/home-assistant/base:latest`) y no hay `build.yaml`. Si lo ves, es que tienes una copia vieja: actualiza y reconstruye.

---

## La instalación/reconstrucción tarda muchísimo o falla

La primera construcción descarga **Chromium, Xvfb y ffmpeg** (para la ruta DLNA), que pesan bastante. Es **normal** que tarde varios minutos la primera vez. Si falla por espacio, libera espacio en el host y reintenta. Si solo vas a usar la ruta **webOS**, igualmente se instalan (van en la imagen), pero no se ejecutan salvo que uses DLNA.

---

## La TV no se enciende

- Revisa que la `mac` de la TV es correcta.
- Activa en la TV el **encendido por red**: en LG, **«LG Connect Apps» / «Mobile TV On»**.
- La TV y Home Assistant deben estar en la **misma red**. El «paquete mágico» no cruza routers/VLAN sin configuración extra.

---

## No abre el navegador en la TV (ruta webOS)

- La **primera vez** hay que **aceptar en la pantalla de la TV** el aviso de permiso (con el mando). Si no, no habrá clave guardada.
- Comprueba que **«LG Connect Apps»** está activado.
- Si cambiaste la TV o reseteaste su clave, borra `/data/claves.json` del complemento y vuelve a proyectar para re-emparejar.

---

## La TV no la encuentra «Buscar TVs en la red»

- SSDP solo ve aparatos en el **mismo segmento de red**. Si tu TV está en otra VLAN/subred, no aparecerá.
- Algunas TVs tardan en anunciarse; prueba de nuevo tras encenderla.
- Aun sin descubrirla, puedes ponerla a mano en `tvs` con su `host` (IP) y `mac`.

---

## DLNA no reproduce (pantalla negra o error en la TV)

- Muchas TVs **LG no reproducen HLS** por DLNA. En LG usa la ruta **`webos`** (`ruta_preferida: "webos"`), que es mejor de todos modos.
- La ruta DLNA está pensada para TVs sin navegador controlable.

---

## El complemento no arranca tras editar `run.sh`

Si editaste `run.sh` en Windows, puede haberse guardado con saltos de línea **CRLF**, y entonces el `#!/usr/bin/with-contenv sh` se rompe («not found»). Debe estar en **LF**. El repositorio incluye un `.gitattributes` que fuerza LF en `run.sh`; si lo editas a mano, guárdalo en LF.

---

## La integración registra «Detected blocking call» (SSL)

Arreglado en la versión 2.1.1: el cliente webOS ya no carga los certificados por defecto en el event loop. Actualiza la integración (HACS → actualizar, o vuelve a copiar la carpeta) y reinicia Home Assistant.
