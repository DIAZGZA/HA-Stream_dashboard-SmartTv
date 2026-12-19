# Imagen base de Home Assistant (multi-arquitectura). Antes venía de build.yaml,
# ahora se declara aquí (build.yaml quedó deprecado en Supervisor 2026.04).
ARG BUILD_FROM=ghcr.io/home-assistant/base:latest
FROM ${BUILD_FROM}

# Chromium + Xvfb (pantalla oculta) + ffmpeg para la ruta DLNA (vídeo).
# aiohttp para el servidor y para hablar con la TV (webOS y DLNA).
RUN apk add --no-cache python3 py3-aiohttp chromium xvfb ffmpeg ttf-dejavu \
    || (apk add --no-cache python3 py3-pip chromium xvfb ffmpeg ttf-dejavu \
        && pip3 install --break-system-packages --no-cache-dir aiohttp)

COPY app /app/app
COPY run.sh /run.sh
RUN chmod a+x /run.sh

CMD ["/run.sh"]
