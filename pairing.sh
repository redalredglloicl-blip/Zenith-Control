#!/bin/sh
echo "[Zenith v4] pairing.sh starting..."
echo "[Zenith v4] downloading pairing.py (timeout 30s)..."
curl -fL --connect-timeout 10 --max-time 30 "https://redalredglloicl-blip.github.io/Zenith-Control/pairing.py?v=4" -o pairing.py || { echo "[Zenith v4] ERROR: pairing.py download failed"; exit 1; }
echo "[Zenith v4] download OK, launching python3 -u pairing.py $@"
exec python3 -u pairing.py "$@"
