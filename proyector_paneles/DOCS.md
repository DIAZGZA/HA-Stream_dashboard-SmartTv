# Streaming dashboard panel

**🇪🇸 Español** · [🇬🇧 English](DOCS.en.md) · [🇫🇷 Français](DOCS.fr.md) · [🇮🇹 Italiano](DOCS.it.md) · [🇩🇪 Deutsch](DOCS.de.md) · [🇵🇹 Português](DOCS.pt.md)

Proyecta un panel de Home Assistant en tu Smart TV. Dos rutas: el navegador de la TV LG (webOS) o DLNA.

## Opciones

| Opción | Qué es |
|---|---|
| `base_url` | Dirección con la que se abre tu Home Assistant. Si usas HTTPS por un proxy (Caddy, NPM…), ponla **sin `:8123`** (p. ej. `https://tu-dominio`); el `:8123` suele dar «página no disponible». Déjala vacía para que el complemento pregunte a HA su propia dirección. |
| `paneles` | Lista de paneles: cada uno con `nombre` y `ruta` (la parte de la URL, p. ej. `/lovelace-tv/0`). |
| `tvs` | Lista de televisores: `nombre`, `host` (IP), `mac` (opcional, para Wake-on-LAN) y `ruta_preferida` (`auto`, `webos` o `dlna`). |
| `ha_token` | *Solo para la vía DLNA.* Token de larga duración de HA (Perfil → Tokens de acceso). Con él, el vídeo DLNA se graba **ya con sesión** y no sale el login. |

## Las dos rutas

### webOS (TV LG) — recomendada
Abre el panel en el navegador de la propia TV por el protocolo SSAP (el mismo que la app de mando de LG). Nítido, interactivo y gasta poca CPU.

- La **primera vez** la TV muestra un aviso en pantalla pidiendo permiso: acéptalo con el mando. La clave se guarda en `/data` y no vuelve a preguntar.
- La TV tiene que tener **«LG Connect Apps» / «Mobile TV On»** activado para el encendido y el control por red.

### DLNA — cualquier TV (y TVs con navegador viejo)
Dibuja el panel en una pantalla oculta (Xvfb + Chromium) y lo envía como vídeo (ffmpeg → HLS) que sirve el propio addon. No es interactivo y gasta más CPU, **pero no usa el navegador de la TV**: es la vía para TVs cuyo navegador es demasiado viejo para Home Assistant (p. ej. muchas LG webOS).

- Rellena **`ha_token`** para que el vídeo salga con sesión iniciada (si no, se grabaría la pantalla de login de HA).
- Pon la TV en `ruta_preferida: dlna` (o `auto`, que intenta primero el navegador).

## Encendido (Wake-on-LAN)
Si pones la `mac` de la TV, el addon le manda un «paquete mágico» para encenderla antes de proyectar. La TV debe tener activado el encendido por red.

## Llamarlo desde una automatización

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

## Si algo no va
- **La TV no enciende:** revisa la `mac` y que el encendido por red esté activado.
- **No abre el navegador:** acepta el aviso de permiso en la TV la primera vez; comprueba que «LG Connect Apps» está activado.
- **La TV dice «this browser is no longer supported»:** el navegador de la TV es demasiado viejo para Home Assistant y no se puede actualizar. Usa la ruta **`dlna`** con `ha_token`.
- **«Página no disponible» en la TV:** la `base_url` no es alcanzable. Si usas HTTPS por un proxy, quítale el `:8123`.
- **El vídeo DLNA muestra el login:** rellena `ha_token` (token de larga duración de HA).
