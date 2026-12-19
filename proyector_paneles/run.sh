#!/usr/bin/with-contenv sh
# Arranca el servidor del addon.
# with-contenv carga las variables del Supervisor (SUPERVISOR_TOKEN, etc.).
cd /app || exit 1
exec python3 -m app.main
