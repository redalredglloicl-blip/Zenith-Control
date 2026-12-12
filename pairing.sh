#!/bin/sh
# Zenith-Control: real RemotePairing via siboot engine, pairing-only.
# No signer, no install, no account. No od: python3 only.
set -eu
exec python3 - <<'PY'
import base64, hashlib, os, subprocess, sys, urllib.request, zipfile
from pathlib import Path
DOCS = Path.home() / "Documents"
OUT = DOCS / "Zenith-Control-export"
ENG = DOCS / ".zenith-siboot"
ZIP = ENG / "siboot.zip"
URL = "https://raw.githubusercontent.com/FrizzleM/siboot/main/ashell/siboot.zip"
OUT.mkdir(parents=True, exist_ok=True)
ENG.mkdir(parents=True, exist_ok=True)
print("Zenith-Control pairing only (siboot engine). No signer/install/account.")
print("Before: Wi-Fi on, Loopback/WireGuard VPN on, Developer Mode on.")
print("When a code appears: Settings > Privacy & Security > Developer Mode > Pair with Xcode > enter code.")
roots = list(ENG.rglob("pairing/flow.py"))
if not roots:
    print("Downloading siboot engine...")
    try:
        subprocess.run(["curl", "-fsSL", URL, "-o", str(ZIP)], check=True)
    except Exception:
        urllib.request.urlretrieve(URL, ZIP)
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(ENG)
    roots = list(ENG.rglob("pairing/flow.py"))
if not roots:
    sys.exit("siboot pairing engine not found in zip")
sys.path.insert(0, str(roots[0].parents[2]))
from siboot.pairing import flow
def on_event(kind, value=None):
    if kind == "code":
        print("\nPAIRING CODE:", value)
        print("Enter it in Settings > Privacy & Security > Developer Mode > Pair with Xcode")
    elif kind == "waiting":
        print("Waiting for iPhone pairing service...")
    elif kind == "wrong":
        print("Wrong code, use the new code.")
    elif kind == "paired":
        print("Paired:", value)
    else:
        print(kind, value)
try:
    record = flow.load_record()
except Exception:
    record = None
if record:
    print("Existing RemotePairing record found, exporting it.")
else:
    record = flow.run(on_event, None)
src = Path(flow.record_path())
if not src.exists():
    cands = list(DOCS.rglob("pairing.plist")) + list(DOCS.rglob("rp_pairing_file.plist"))
    if not cands:
        sys.exit("Pairing finished but pairing.plist not found")
    src = cands[0]
data = src.read_bytes()
for name in ("RemotePairing.plist", "rp_pairing_file.plist"):
    p = OUT / name
    p.write_bytes(data)
    try:
        os.chmod(p, 0o600)
    except Exception:
        pass
(OUT / "RemotePairing.plist.b64").write_bytes(base64.b64encode(data))
(OUT / "RemotePairing.plist.sha256").write_text(hashlib.sha256(data).hexdigest() + "  RemotePairing.plist\n")
print("Exported real RemotePairing file:")
print(OUT / "RemotePairing.plist")
print("Share it with Lina via Tailscale only. Never upload it to GitHub.")
PY
