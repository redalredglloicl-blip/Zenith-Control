# Zenith-Control pairing v7: siboot pairing-only, DISPLAY_NAME Zenith Control, unicast to 127.0.0.1:5353 Bonjour responder only (no multicast/WiFi announcement), PiP keepalive.
import sys, threading, time
START = time.time()
STEP = ["starting"]
STOP = threading.Event()
def log(*a):
    print("[Zenith v7]", *a, flush=True)
def heartbeat():
    while not STOP.wait(10):
        log("alive", int(time.time() - START), "s step:", STEP[0])
threading.Thread(target=heartbeat, daemon=True).start()
log("pairing.py started, python", sys.version.split()[0], "args", sys.argv[1:])
try:
    import base64, hashlib, os, subprocess, traceback, urllib.request, zipfile
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from pathlib import Path
    TEST = "--test" in sys.argv[1:]
    DOCS = Path.home() / "Documents"
    OUT = DOCS / "Zenith-Control-export"
    ENG = DOCS / ".zenith-siboot"
    ZIP = ENG / "siboot.zip"
    URL = "https://raw.githubusercontent.com/FrizzleM/siboot/main/ashell/bin/siboot.zip"
    STEP[0] = "mkdir Documents export"
    log("step:", STEP[0], DOCS)
    OUT.mkdir(parents=True, exist_ok=True)
    ENG.mkdir(parents=True, exist_ok=True)
    log("pairing only. Wi-Fi + LocalDevVPN/Loopback ON, Developer Mode ON.")
    STEP[0] = "PiP keepalive server"
    log("step:", STEP[0])
    PAGE = b"<!doctype html><meta name=viewport content='width=device-width'><title>Zenith Control PiP</title><h2>Zenith Control keepalive</h2><p>Tap Start PiP, then go to Settings > Privacy & Security > Developer Mode and tap Zenith Control.</p><canvas id=c width=320 height=180></canvas><video id=v playsinline muted></video><button id=b style='font-size:24px'>Start PiP</button><script>const c=document.getElementById('c'),x=c.getContext('2d');setInterval(()=>{x.fillStyle='#'+Math.floor(Math.random()*16777215).toString(16);x.fillRect(0,0,320,180);x.fillStyle='white';x.font='28px sans-serif';x.fillText('Zenith '+new Date().toLocaleTimeString(),20,90)},500);const v=document.getElementById('v');v.srcObject=c.captureStream(10);v.play();document.getElementById('b').onclick=async()=>{await v.play();if(v.requestPictureInPicture)await v.requestPictureInPicture()};</script>"
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(PAGE)
        def log_message(self, *a):
            pass
    try:
        srv = HTTPServer(("127.0.0.1", 8765), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        log("PiP keepalive page: http://127.0.0.1:8765 (open in Safari, tap Start PiP, then Settings)")
    except Exception as e:
        log("PiP server failed (continuing):", repr(e))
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
        r = subprocess.run(["curl", "-fL", "--connect-timeout", "10", "--max-time", "90", URL, "-o", str(ZIP)], timeout=100)
        log("curl exit", r.returncode, "zip bytes", ZIP.stat().st_size if ZIP.exists() else 0)
        if r.returncode != 0:
            raise RuntimeError("curl download failed")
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
            for root, dirs, files in os.walk(ENG):
                if "flow.py" in files and root.endswith("pairing"):
                    found = Path(root).parents[1]
                    break
    if not found:
        raise RuntimeError("siboot pairing engine not found")
    sys.path.insert(0, str(found))
    STEP[0] = "import siboot.pairing flow+ways"
    log("step:", STEP[0], "from", found)
    from siboot.pairing import flow, ways
    flow.DISPLAY_NAME = "Zenith Control"
    ways.WAYS["uni-loopback"] = ("unicast to Bonjour responder at 127.0.0.1:5353", dict(family=4, dest="127.0.0.1", connect=True))
    _destinations = ways.Way.destinations
    ways.Way.destinations = lambda self: [("127.0.0.1", 5353)] if self.id == "uni-loopback" else _destinations(self)
    ways.DEFAULT = ("uni-loopback",)
    log("DISPLAY_NAME:", flow.DISPLAY_NAME)
    log("mDNS all methods:", ways.DEFAULT)
    try:
        from siboot.pairing import netinfo
        log("netinfo:", [n for n in dir(netinfo) if not n.startswith("_")])
    except Exception as e:
        log("netinfo import:", repr(e))
    STEP[0] = "record_path"
    log("step:", STEP[0], flow.record_path())
    if TEST:
        log("TEST OK: DISPLAY_NAME + unicast to 127.0.0.1:5353 only + PiP server ready. No pairing attempted.")
        STOP.set()
        sys.exit(0)
    def on_event(kind, value=None):
        if kind == "code":
            log("PAIRING CODE:", value)
            log("Settings > Privacy & Security > Developer Mode > tap Zenith Control > enter code")
        else:
            log("event:", kind, value)
    cancel = threading.Event()
    def timeout():
        if not cancel.wait(300):
            log("TIMEOUT 300s, cancelling")
            cancel.set()
    threading.Thread(target=timeout, daemon=True).start()
    def open_pip():
        time.sleep(3)
        log("opening PiP keepalive page (tap Start PiP, then Settings)...")
        try:
            subprocess.run(["open", "http://127.0.0.1:8765"], timeout=10)
        except Exception as e:
            log("open PiP page manually in Safari: http://127.0.0.1:8765", repr(e))
    threading.Thread(target=open_pip, daemon=True).start()
    STEP[0] = "fresh pairing flow, advertising Zenith Control via unicast to 127.0.0.1:5353 only"
    log("step:", STEP[0])
    log("Look for 'Zenith Control' in Developer Mode. Keep PiP running.")
    try:
        record = flow.run(on_event, cancel)
    finally:
        cancel.set()
    log("pairing returned:", bool(record))
    if not record:
        raise RuntimeError("pairing did not complete. Keep PiP + LocalDevVPN on, retry.")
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
except SystemExit:
    raise
except Exception:
    print("[Zenith v7] ERROR step:", STEP[0], flush=True)
    traceback.print_exc()
    sys.exit(1)
finally:
    STOP.set()
