#!/bin/bash
# Lance la collecte en empêchant la mise en veille automatique du Mac.
cd "$(dirname "$0")" || exit 1
if command -v caffeinate >/dev/null; then
  exec caffeinate -i -s python3 collecteur_bus.py collecter
fi
exec python3 collecteur_bus.py collecter
