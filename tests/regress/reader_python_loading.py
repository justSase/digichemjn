"""Loading Python in the reader on a bad line (track T, 27.12.2026; the reader gave up after 90 s, a full room needed 84 s).

    python3 tests/regress/reader_python_loading.py --pyodide DIR [--dist dist] [--only L1,L2] [--shots DIR]
A server of its own with the real Pyodide files that can be slow, refuse or fall silent. Coding exercise 1 of Sets.
  L1  a good line: the solution is right; the time is printed
  L2  every file answers 503 with Retry-After twice and comes the third time: still right; no try before the pause it asked for
  L3  a line so slow that loading takes more than 90 s: still right; the line shows MB of MB, never goes back, and the total stays;
      the row of buttons keeps its height while it shows
  L4  the server falls silent in the middle of a file: the sentence that Python could not load, after 60 to 80 s, not before;
      the button works again, and with the server back the next try is right
  L5  the files are not there (404): the sentence comes within 10 s, no waiting for more tries
  L6  the live figure, every file failing once: Python draws in the end
exit 0 = PYTHON LOADING OK."""
import functools
import glob
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1:]


def opt(key, default=None):
    return A[A.index(key) + 1] if key in A else default


DIST = os.path.abspath(opt("--dist", os.path.join(os.path.dirname(os.path.dirname(HERE)), "dist")))
PYO = opt("--pyodide", os.environ.get("DIGICHEM_PYODIDE_DIR", ""))
ONLY = (opt("--only") or "L1,L2,L3,L4,L5,L6").split(",")
SHOTS = opt("--shots")
CHROME = os.environ.get("DIGICHEM_CHROME")
HULL = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
MODE = {"fail": 0, "after": None, "rate": 0, "silent": False, "missing": False}
SEEN, LOCK, BUCKET = {}, threading.Lock(), {"t": 0.0}
fails = []


def row(name, ok, detail):
    print("%-3s %s  %s" % (name, "ok  " if ok else "RED ", str(detail)[:300]), flush=True)
    if not ok:
        fails.append(name)


class Handler(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm", ".js": "text/javascript"}

    def log_message(self, *a):
        pass

    def head(self, code, size, extra=()):
        self.send_response(code)
        self.send_header("Content-Length", str(size))
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if re.fullmatch(r"/huelle/[^/]+/manifest\.json", path):
            with open(os.path.join(DIST, path.lstrip("/")), encoding="utf-8") as fh:
                data = json.dumps(dict(json.load(fh), pyodide="/pyodide/0.27.7/")).encode()
            self.head(200, len(data), [("Content-Type", "application/json")])
            self.wfile.write(data)
            return None
        m = re.match(r"^/pyodide/[^/]+/([\w.+-]+)$", path)
        if not m:
            return super().do_GET()
        name = m.group(1)
        with LOCK:
            SEEN.setdefault(name, []).append(time.time())
            nth = len(SEEN[name])
        if MODE["missing"]:
            return self.head(404, 0)
        if nth <= MODE["fail"]:
            return self.head(503, 0, [("Retry-After", str(MODE["after"]))] if MODE["after"] else [])
        with open(os.path.join(PYO, name), "rb") as fh:
            data = fh.read()
        kind = self.extensions_map.get(os.path.splitext(name)[1], "application/octet-stream")
        self.head(200, len(data), [("Content-Type", kind), ("Cache-Control", "public, max-age=31536000, immutable")])
        step = 32768
        for i in range(0, len(data), step):
            if MODE["silent"] and name.endswith(".wasm") and i > len(data) // 3:
                while MODE["silent"]:
                    time.sleep(0.5)
                return None
            if MODE["rate"]:      # one line for all files together
                with LOCK:
                    BUCKET["t"] = max(BUCKET["t"], time.time()) + step / MODE["rate"]
                    wait = BUCKET["t"] - time.time()
                time.sleep(max(0, wait))
            try:
                self.wfile.write(data[i:i + step])
            except OSError:
                return None
        return None


SOLUTION = "def about(A):\n    n = len(set(A))\n    return n, 2 ** n\n"
HEIGHT = [0, 0]
TALL = "(q) => Math.round(document.querySelector(q + ' .l-aktionen').getBoundingClientRect().height)"
CARD = ".l-seite:not([hidden]) [data-kind=code]"


def fresh(browser, **mode):
    MODE.update({"fail": 0, "after": None, "rate": 0, "silent": False, "missing": False}, **mode)
    SEEN.clear()
    c = browser.new_context(viewport={"width": 1366, "height": 900})
    pg = c.new_page()
    with open(os.path.join(DIST, "inhalt", "sets", "aktuell.json"), encoding="utf-8") as fh:
        ver = json.load(fh)["v"]
    pg.goto("http://127.0.0.1:%d/huelle/%s/lesen.html?nb=sets&v=%s&lang=de" % (srv.server_address[1], HULL, ver))
    pg.wait_for_selector(".l-app[data-bereit]", state="attached")
    pg.wait_for_timeout(400)
    pg.evaluate("() => __nbReader.geh('k1', 'code')")
    pg.wait_for_timeout(200)
    return c, pg


def press(pg, limit, shot=None):
    """Run the solution; (seconds, status line at the end, feedback, every status line on the way)."""
    pg.fill(CARD + " textarea", SOLUTION)
    pg.evaluate("""(q) => { window.__said = []; const e = document.querySelector(q + ' .l-runst');
      new MutationObserver(() => window.__said.push(e.textContent)).observe(e, {childList: true, characterData: true, subtree: true}); }""", CARD)
    HEIGHT[0] = pg.evaluate(TALL, CARD)
    t0 = time.time()
    pg.click(CARD + " .nbrw-run")
    if shot:
        pg.wait_for_function("() => window.__said.some(x => /\\d von \\d+ MB/.test(x) && !/ 0 von/.test(x))", timeout=60000)
        HEIGHT[1] = pg.evaluate(TALL, CARD)
        if SHOTS:
            pg.query_selector(CARD).screenshot(path=os.path.join(SHOTS, shot))
    pg.wait_for_function("(q) => !document.querySelector(q + ' .nbrw-run').disabled", arg=CARD, timeout=limit * 1000)
    dt = time.time() - t0
    return dt, pg.inner_text(CARD + " .l-runst"), pg.evaluate("(q) => (document.querySelector(q + ' .l-rueck:not([hidden])') || {}).innerText || ''", CARD), pg.evaluate("() => window.__said")


if not (PYO and glob.glob(os.path.join(PYO, "numpy*.whl"))):
    row("L0", False, "NOT RUN: no Pyodide with packages (--pyodide DIR)")
    sys.exit(1)
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Handler, directory=DIST))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
    if "L1" in ONLY:
        c, pg = fresh(b)
        dt, line, back, said = press(pg, 120)
        row("L1", "Richtig" in back, "%.1f s, %d files, %d requests · %r" % (dt, len(SEEN), sum(map(len, SEEN.values())), back[:40]))
        c.close()
    if "L2" in ONLY:
        c, pg = fresh(b, fail=2, after=4)
        dt, line, back, said = press(pg, 200)
        gaps = [y - x for v in SEEN.values() for x, y in zip(v[:3], v[1:3])]
        row("L2", "Richtig" in back and len(gaps) > 5 and min(gaps) >= 4, "%.1f s, shortest pause %.1f s (asked for: 4), longest %.1f s" % (dt, min(gaps or [0]), max(gaps or [0])))
        c.close()
    if "L3" in ONLY:
        c, pg = fresh(b, rate=170000)
        dt, line, back, said = press(pg, 400, "laden.png")
        mb = [int(m.group(1)) for m in (re.search(r"(\d+) von \d+ MB", x) for x in said) if m]
        total = sorted({m.group(1) for m in (re.search(r"von (\d+) MB", x) for x in said) if m})
        row("L3", dt > 90 and "Richtig" in back and len(mb) > 8 and mb == sorted(mb) and len(total) == 1 and HEIGHT[0] == HEIGHT[1], "%.0f s · MB shown %s…%s in %d steps, going back: %s, totals %s, row height %s" % (dt, mb[:3], mb[-1:], len(mb), mb != sorted(mb), total, HEIGHT))
        c.close()
    if "L4" in ONLY:
        c, pg = fresh(b, silent=True)
        dt, line, back, said = press(pg, 200)
        MODE["silent"] = False
        first = "Python kann hier nicht laden" in line
        dt2, line2, back2, _ = press(pg, 120)
        row("L4", first and 60 <= dt <= 80 and "Richtig" in back2, "given up after %.0f s: %r · next try: %s in %.1f s" % (dt, line[:50], back2[:8], dt2))
        c.close()
    if "L5" in ONLY:
        c, pg = fresh(b, missing=True)
        dt, line, back, said = press(pg, 120)
        row("L5", "Python kann hier nicht laden" in line and dt < 10, "%.1f s · %r" % (dt, line[:60]))
        c.close()
    if "L6" in ONLY:
        c, pg = fresh(b, fail=1)
        with open(os.path.join(DIST, "inhalt", "intro-modeling", "aktuell.json"), encoding="utf-8") as fh:
            ver = json.load(fh)["v"]
        pg.goto("http://127.0.0.1:%d/huelle/%s/lesen.html?nb=intro-modeling&v=%s&lang=de" % (srv.server_address[1], HULL, ver))
        pg.wait_for_selector(".l-app[data-bereit]", state="attached")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { __nbReader.geh('k1', 'abbildung'); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const r = document.querySelector('.l-seite:not([hidden]) .l-abb input[type=range]'); r.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})); r.value = String(+r.value + 1); r.dispatchEvent(new Event('input', {bubbles: true})); }")
        t0 = time.time()
        try:
            pg.wait_for_selector(".l-seite:not([hidden]) [data-live=live]", state="attached", timeout=90000)
            ok = True
        except Exception:
            ok = False
        row("L6", ok, "live after %.1f s · %s" % (time.time() - t0, pg.evaluate("() => [...document.querySelectorAll('.l-seite:not([hidden]) [data-live]')].map(e => e.getAttribute('data-live'))")))
        c.close()
    b.close()
print("PYTHON LOADING OK" if not fails else "PYTHON LOADING RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
