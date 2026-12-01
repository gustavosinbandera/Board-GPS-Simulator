#!/bin/bash
cd "$(dirname "$0")" || exit 1
python="$HOME/Projects/tuya-local-setup/.venv/bin/python"
if [ ! -x "$python" ]; then
  echo "No se encuentra el entorno Python MQTT: $python"
  exit 1
fi
exec "$python" server.py
