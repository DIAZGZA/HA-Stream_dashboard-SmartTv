#!/bin/sh
# Arranca el servidor del addon.
cd /app || exit 1
exec python3 -m app.main
