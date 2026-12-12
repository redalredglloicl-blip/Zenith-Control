#!/bin/sh
echo "[Zenith v5] pairing.sh starting..."
echo "[Zenith v5] downloading pairing.py (timeout 30s)..."
curl -fL --connect-timeout 10 --max-time 30 "https://redalredglloicl-blip.github.io/Zenith-Control/pairing.py?v=5" -o pairing.py || { echo "[Zenith v5] ERROR: pairing.py download failed"; exit 1; }
echo "[Zenith v5] download OK, launching python3 -u pairing.py $@"
exec python3 -u pairing.py "$@"
