#!/bin/sh
# Zenith-Control pairing only for a-Shell. No signer, no install, no network.
set -eu
OUT="$HOME/Documents/Zenith-Control-export"
mkdir -p "$OUT"
if command -v openssl >/dev/null 2>&1; then
RAW=$(openssl rand -hex 6)
elif [ -r /dev/urandom ]; then
RAW=$(od -An -N6 -tx1 /dev/urandom | tr -d ' \n')
else
RAW=$(date +%s)$$ 
fi
RAW=$(printf %s "$RAW" | tr 'a-f' 'A-F' | cut -c1-12)
while [ ${#RAW} -lt 12 ]; do RAW="${RAW}0"; done
CODE="ZENITH-$(printf %s "$RAW" | cut -c1-4)-$(printf %s "$RAW" | cut -c5-8)-$(printf %s "$RAW" | cut -c9-12)"
NOW=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date)
HOST=$(hostname 2>/dev/null || echo iPhone)
printf '{\n  "type": "zenith-pairing",\n  "version": 1,\n  "code": "%s",\n  "created_utc": "%s",\n  "device": "%s"\n}\n' "$CODE" "$NOW" "$HOST" > "$OUT/pairing.json"
printf '%s\n' "$CODE" > "$OUT/pairing.txt"
chmod 600 "$OUT/pairing.json" "$OUT/pairing.txt" 2>/dev/null || true
if command -v base64 >/dev/null 2>&1; then base64 "$OUT/pairing.json" > "$OUT/pairing.json.b64"; fi
echo "Pairing code:"
echo "$CODE"
echo "Exported: $OUT/pairing.json"
ls -l "$OUT"
echo "Share the code/file with Lina via Tailscale only. Do not upload it to GitHub."
