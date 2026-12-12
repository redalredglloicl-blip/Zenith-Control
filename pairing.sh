#!/bin/sh
echo "[Zenith v3] pairing starting..."
echo "[Zenith v3] python3 check:"
python3 --version || { echo "[Zenith v3] ERROR: python3 not found"; exit 1; }
echo "[Zenith v3] launching pairing engine (unbuffered)..."
exec python3 -u - "$@" <<'PY'
import base64, hashlib, os, subprocess, sys, threading, time, traceback, urllib.request, zipfile
from pathlib import Path
def log(*a):
    print("[Zenith v3]", *a, flush=True)
try:
    log("python", sys.version.split()[0], "args", sys.argv[1:])
    TEST = "--test" in sys.argv[1:]
    DOCS = Path.home() / "Documents"
    OUT = DOCS / "Zenith-Control-export"
    ENG = DOCS / ".zenith-siboot"
    ZIP = ENG / "siboot.zip"
    URL = "https://raw.githubusercontent.com/FrizzleM/siboot/main/ashell/siboot.zip"
    log("Documents:", DOCS)
    OUT.mkdir(parents=True, exist_ok=True)
    ENG.mkdir(parents=True, exist_ok=True)
    log("pairing only (siboot). No signer/install/account.")
    log("Before: Wi-Fi on, Loopback/WireGuard VPN on, Developer Mode on.")
    roots = list(ENG.rglob("pairing/flow.py"))
    log("engine present:", bool(roots))
    if not roots:
        log("downloading siboot engine (timeout 90s)...")
        try:
            r = subprocess.run(["curl", "-fL", "--connect-timeout", "10", "--max-time", "90", URL, "-o", str(ZIP)], timeout=100)
            log("curl exit", r.returncode, "zip bytes", ZIP.stat().st_size if ZIP.exists() else 0)
            if r.returncode != 0:
                raise RuntimeError("curl failed")
        except Exception as e:
            log("curl failed, trying urllib:", repr(e))
            with urllib.request.urlopen(URL, timeout=30) as resp, open(ZIP, "wb") as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    log("downloaded", ZIP.stat().st_size, "bytes")
        log("unzipping engine...")
        with zipfile.ZipFile(ZIP) as z:
            log("zip entries", len(z.namelist()))
            z.extractall(ENG)
        roots = list(ENG.rglob("pairing/flow.py"))
        log("engine after unzip:", roots[:1])
    if not roots:
        raise RuntimeError("siboot pairing engine not found in zip")
    sys.path.insert(0, str(roots[0].parents[2]))
    log("importing siboot.pairing.flow...")
    from siboot.pairing import flow
    log("import OK; run/load_record/record_path:", callable(getattr(flow, "run", None)), callable(getattr(flow, "load_record", None)), callable(getattr(flow, "record_path", None)))
    log("record_path:", flow.record_path())
    if TEST:
        log("TEST OK: download/import/logic ready. No pairing attempted.")
        sys.exit(0)
    def on_event(kind, value=None):
        if kind == "code":
            log("PAIRING CODE:", value)
            log("Enter it: Settings > Privacy & Security > Developer Mode > Pair with Xcode")
        else:
            log("event:", kind, value)
    try:
        record = flow.load_record()
    except Exception as e:
        log("load_record:", repr(e))
        record = None
    log("existing record:", bool(record))
    if not record:
        cancel = threading.Event()
        start = time.time()
        def heartbeat():
            while not cancel.is_set():
                if cancel.wait(15):
                    break
                log("still pairing...", int(time.time() - start), "s (timeout 240s). Keep a-Shell open; enter code in Settings when shown.")
                if time.time() - start > 240:
                    log("TIMEOUT 240s, cancelling pairing.")
                    cancel.set()
        threading.Thread(target=heartbeat, daemon=True).start()
        log("starting real pairing flow now...")
        try:
            record = flow.run(on_event, cancel)
        finally:
            cancel.set()
        log("pairing flow returned:", bool(record))
        if not record:
            raise RuntimeError("pairing did not complete (timeout/cancelled/no record). Check Wi-Fi + Loopback VPN + Developer Mode, then retry.")
    src = Path(flow.record_path())
    log("export source:", src, "exists", src.exists())
    if not src.exists():
        cands = list(DOCS.rglob("pairing.plist")) + list(DOCS.rglob("rp_pairing_file.plist"))
        log("fallback candidates:", cands[:3])
        if not cands:
            raise RuntimeError("pairing.plist not found after pairing")
        src = cands[0]
    data = src.read_bytes()
    log("RemotePairing bytes:", len(data))
    for name in ("RemotePairing.plist", "rp_pairing_file.plist"):
        p = OUT / name
        p.write_bytes(data)
        try:
            os.chmod(p, 0o600)
        except Exception:
            pass
        log("wrote", p)
    (OUT / "RemotePairing.plist.b64").write_bytes(base64.b64encode(data))
    (OUT / "RemotePairing.plist.sha256").write_text(hashlib.sha256(data).hexdigest() + "  RemotePairing.plist\n")
    log("DONE. Exported real RemotePairing file to", OUT / "RemotePairing.plist")
    log("Share with Lina via Tailscale only. Never upload to GitHub.")
except SystemExit:
    raise
except Exception:
    print("[Zenith v3] ERROR:", flush=True)
    traceback.print_exc()
    sys.exit(1)
PY
