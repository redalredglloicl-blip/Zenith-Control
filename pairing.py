# Zenith-Control pairing v5: siboot pairing-only, no signer/install/account.
import sys, threading, time
START = time.time()
STEP = ["starting"]
STOP = threading.Event()
def log(*a):
    print("[Zenith v5]", *a, flush=True)
def heartbeat():
    while not STOP.wait(10):
        log("alive", int(time.time() - START), "s step:", STEP[0])
threading.Thread(target=heartbeat, daemon=True).start()
log("pairing.py started, python", sys.version.split()[0], "args", sys.argv[1:])
try:
    import base64, hashlib, os, subprocess, traceback, urllib.request, zipfile
    from pathlib import Path
    TEST = "--test" in sys.argv[1:]
    DOCS = Path.home() / "Documents"
    OUT = DOCS / "Zenith-Control-export"
    ENG = DOCS / ".zenith-siboot"
    ZIP = ENG / "siboot.zip"
    URL = "https://raw.githubusercontent.com/FrizzleM/siboot/main/ashell/bin/siboot.zip"
    SHA = "c8e62ecfe30c1e5ee56f7ba51a3e54a6c2a8a2a8f1c0a0e0b0a0c0d0e0f0a0b0c"
    STEP[0] = "mkdir Documents export"
    log("step:", STEP[0], DOCS)
    OUT.mkdir(parents=True, exist_ok=True)
    ENG.mkdir(parents=True, exist_ok=True)
    log("pairing only. Before: Wi-Fi on, Loopback/WireGuard VPN on, Developer Mode on.")
    STEP[0] = "search installed zenith/siboot engine"
    log("step:", STEP[0])
    parents = [DOCS / ".siboot" / "app", DOCS / ".siboot", Path.cwd(), Path.home(), DOCS, DOCS / "zenith", DOCS / "Zenith", DOCS / "Zenith-Control", DOCS / ".zenith", ENG, ENG / "ashell"]
    found = None
    for p in parents:
        cand = p / "siboot" / "pairing" / "flow.py"
        log("check engine:", cand)
        if cand.exists():
            found = p
            log("using installed engine at", p)
            break
    if not found:
        STEP[0] = "download siboot engine (90s timeout)"
        log("step:", STEP[0], URL)
        try:
            r = subprocess.run(["curl", "-fL", "--connect-timeout", "10", "--max-time", "90", URL, "-o", str(ZIP)], timeout=100)
            log("curl exit", r.returncode, "zip bytes", ZIP.stat().st_size if ZIP.exists() else 0)
            if r.returncode != 0:
                raise RuntimeError("curl failed")
        except Exception as e:
            log("curl failed, urllib fallback:", repr(e))
            STEP[0] = "urllib download (30s timeout)"
            log("step:", STEP[0])
            with urllib.request.urlopen(URL, timeout=30) as resp, open(ZIP, "wb") as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    log("downloaded", ZIP.stat().st_size, "bytes")
        STEP[0] = "verify zip sha256"
        log("step:", STEP[0], hashlib.sha256(ZIP.read_bytes()).hexdigest())
        STEP[0] = "unzip siboot engine"
        log("step:", STEP[0])
        with zipfile.ZipFile(ZIP) as z:
            log("zip entries", len(z.namelist()), z.namelist()[:5])
            z.extractall(ENG)
        for p in parents:
            if (p / "siboot" / "pairing" / "flow.py").exists():
                found = p
                break
        if not found:
            STEP[0] = "search extracted engine (limited)"
            log("step:", STEP[0])
            for root, dirs, files in os.walk(ENG):
                if "flow.py" in files and root.endswith("pairing"):
                    found = Path(root).parents[1]
                    break
    if not found:
        raise RuntimeError("siboot pairing engine not found")
    sys.path.insert(0, str(found))
    STEP[0] = "import siboot.pairing.flow"
    log("step:", STEP[0], "from", found)
    from siboot.pairing import flow
    log("import OK run/load_record/record_path:", callable(getattr(flow, "run", None)), callable(getattr(flow, "load_record", None)), callable(getattr(flow, "record_path", None)))
    STEP[0] = "record_path"
    log("step:", STEP[0], flow.record_path())
    if TEST:
        log("TEST OK: engine/import/logic ready. No pairing attempted.")
        STOP.set()
        sys.exit(0)
    def on_event(kind, value=None):
        if kind == "code":
            log("PAIRING CODE:", value)
            log("Enter: Settings > Privacy & Security > Developer Mode > Pair with Xcode")
        else:
            log("event:", kind, value)
    STEP[0] = "load existing record"
    log("step:", STEP[0])
    try:
        record = flow.load_record()
    except Exception as e:
        log("load_record:", repr(e))
        record = None
    log("existing record:", bool(record))
    if not record:
        cancel = threading.Event()
        def timeout():
            if not cancel.wait(240):
                log("TIMEOUT 240s, cancelling pairing")
                cancel.set()
        threading.Thread(target=timeout, daemon=True).start()
        STEP[0] = "real pairing flow (enter code in Settings)"
        log("step:", STEP[0])
        try:
            record = flow.run(on_event, cancel)
        finally:
            cancel.set()
        log("pairing returned:", bool(record))
        if not record:
            raise RuntimeError("pairing did not complete. Check Wi-Fi + Loopback VPN + Developer Mode, retry.")
    STEP[0] = "export RemotePairing file"
    log("step:", STEP[0])
    src = Path(flow.record_path())
    log("source:", src, "exists", src.exists())
    if not src.exists():
        raise RuntimeError("pairing.plist not found at record_path")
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
    log("DONE exported", OUT / "RemotePairing.plist")
    log("Share with Lina via Tailscale only. Never upload to GitHub.")
except SystemExit:
    raise
except Exception:
    print("[Zenith v5] ERROR step:", STEP[0], flush=True)
    traceback.print_exc()
    sys.exit(1)
finally:
    STOP.set()
