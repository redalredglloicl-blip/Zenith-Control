#!/bin/sh
# Zenith-Control: تصدير pairing من a-Shell على الآيفون. بدون شبكة وبدون signer.
# الاستعمال: sh export-pairing.sh [مسار-ملف-pairing]
set -eu
SRC="${1:-}"
if [ -z "$SRC" ]; then
for f in "$HOME/Documents/pairing.json" "$HOME/pairing.json" ./pairing.json "$HOME/Documents/pairing" ./pairing; do
if [ -f "$f" ]; then SRC="$f"; break; fi
done
fi
if [ -z "$SRC" ] || [ ! -f "$SRC" ]; then
echo "لم أجد ملف pairing. ضعه في مجلد a-Shell عبر Files ثم أعد التشغيل، أو مرّر مساره:" >&2
echo "sh export-pairing.sh ~/Documents/pairing.json" >&2
exit 1
fi
OUT="$HOME/Documents/Zenith-Control-export"
mkdir -p "$OUT"
cp "$SRC" "$OUT/pairing.json"
chmod 600 "$OUT/pairing.json" 2>/dev/null || true
if command -v base64 >/dev/null 2>&1; then base64 "$OUT/pairing.json" > "$OUT/pairing.json.b64"; fi
if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$OUT/pairing.json" > "$OUT/pairing.json.sha256"; fi
echo "تم التصدير إلى: $OUT"
ls -l "$OUT"
echo "انقله إلى لينا عبر Tailscale فقط. لا ترفعه إلى GitHub أبدًا."
