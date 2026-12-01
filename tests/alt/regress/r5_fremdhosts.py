"""R5 (23.11.2026, Werkstatt R5-Notebooks) — KEINE ANFRAGE AN FREMDE HOSTS, im neuen Leser (Ersatz für env_offline_requests.py,
E32 K3: dieselbe Eigenschaft — Datenschutz, DSB: keine Schriften, CDNs, Statistik von außen; Pyodide erst nach einem Klick —, die
alte Fassung wartete auf das alte Fenster: iframe.out … [data-nbrw-act=play]).
    python3 tests/regress/r5_fremdhosts.py [--dist dist] [--nb vorlage,complex-numbers,…] [--ipynb a.ipynb,…] [--pyodide DIR]

  R  lesen.html (dist/, eigener Server mit /pyodide/): laden, jedes Kapitel öffnen, jede Abbildung, das Inhalts- und das
     Aa-Blatt; gezählt wird JEDE Anfrage des Browsers (Seiten, Rahmen, Worker, Schriften, Bilder, fetch/XHR, WebSocket).
     Fremd = nicht 127.0.0.1 / localhost / data: / blob: / about:. Dazu: vor dem ersten ▶ keine Anfrage nach /pyodide/.
  P  danach ▶ an der ersten Programmieraufgabe: Pyodide kommt vom eigenen Server (/pyodide/…), fremd 0.
  L  JupyterLab (echt, --ipynb): die Download-.ipynb, Run All → der Leser im Rahmen, 8 s; fremd 0.
Selbsttest je Zeile (nach dem Zählen, nicht mitgezählt): ein fremdes <img> wird gesehen, sonst ist die Zeile rot.
exit 0 = R5-FREMDHOSTS OK."""
import sys, os, re, json, time, functools, threading, http.server, socketserver, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
NBS = opt("--nb", "vorlage,complex-numbers,intro-modeling,sets,start-here,ml-llm-ai").split(",")
IPY = [x for x in (opt("--ipynb", "") or "").split(",") if x]
PYO = opt("--pyodide", os.environ.get("DIGICHEM_PYODIDE_DIR", "/root/.cache/digichemjn/pyodide-0.27.7/package"))
LOCAL = re.compile(r"^(https?://(127\.0\.0\.1|localhost)(:\d+)?/|data:|blob:|about:|chrome-extension:)")
rows, fails = [], []
def row(n, ok, det):
    rows.append(n); print("%-26s %s  %s" % (n, "ok " if ok else "RED", det), flush=True)
    if not ok: fails.append(n)

class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm", ".js": "text/javascript"}
    def log_message(self, *a): pass
    def translate_path(self, path):
        m = re.match(r"^/pyodide/[^/]+/(.*)$", path.split("?")[0])
        return os.path.join(PYO, m.group(1)) if m else super().translate_path(path)
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); PORT = srv.server_address[1]
TK = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]

def selbsttest(pg, frame=None):
    seen = []
    pg.context.on("request", lambda r: seen.append(r.url) if "fremd-selbsttest.invalid" in r.url else None)
    (frame or pg).evaluate("() => { const i = new Image(); i.src = 'http://fremd-selbsttest.invalid/x.png?' + Date.now(); document.body.appendChild(i); }")
    pg.wait_for_timeout(1500)
    return bool(seen)

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for nb in NBS:
        c = b.new_context(viewport={"width": 1366, "height": 900}); urls = []
        c.on("request", lambda r: urls.append(r.url)); pg = c.new_page()
        pg.goto("http://127.0.0.1:%d/huelle/%s/lesen.html?nb=%s&lang=de" % (PORT, TK, nb))
        pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=30000); pg.wait_for_timeout(800)
        n = pg.evaluate("() => document.querySelectorAll('.l-seite[data-seite^=k]').length")
        pg.evaluate("() => __nbReader.tasks().forEach(t => localStorage.setItem('digichemjn.' + __nbReader.id + '.reader.' + (t.kind === 'code' ? 'code.' : 'task.') + t.key, 'skipped'))")
        pg.reload(); pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=30000)
        for k in range(1, n + 1):
            pg.evaluate("(k) => __nbReader.geh('k' + k, 'abbildung')", k); pg.wait_for_timeout(250)
        for blatt in ("inhalt", "aa"):
            try: pg.evaluate("(b) => { __nbReader.oeffne(b); }", blatt); pg.wait_for_timeout(300); pg.evaluate("() => __nbReader.schliesse && __nbReader.schliesse()")
            except Exception: pass
        pg.evaluate("() => __nbReader.geh('fazit')"); pg.wait_for_timeout(600)
        fremd = sorted({u[:90] for u in urls if not LOCAL.match(u)})
        pyo = [u for u in urls if "/pyodide/" in u]
        row("R %s" % nb, not fremd and not pyo and selbsttest(pg),
            "%d Anfragen · fremd %d %s · /pyodide/ vor ▶ %d" % (len(urls), len(fremd), fremd[:3], len(pyo)))
        code = pg.evaluate("() => { const e = document.querySelector('.nbrw-copy[data-check]'); return e && [e.closest('.l-seite').getAttribute('data-seite'), e.getAttribute('data-task')]; }")
        if code:
            urls.clear()
            pg.evaluate("(s) => __nbReader.geh(s, 'code')", code[0]); pg.wait_for_timeout(300)
            pg.click(".nbrw-copy[data-task=%s] .nbrw-run" % code[1])
            try: pg.wait_for_function("(k) => { const r = document.querySelector('.nbrw-copy[data-task=' + k + '] .nbrw-runst'); return r && /Fertig|Done|Noch|Not|Fehler|Error/.test(r.textContent); }", arg=code[1], timeout=90000)
            except Exception: pass
            fremd = sorted({u[:90] for u in urls if not LOCAL.match(u)}); pyo = [u for u in urls if "/pyodide/" in u]
            row("P %s" % nb, not fremd and len(pyo) > 0, "nach ▶ (%s): %d Anfragen · /pyodide/ %d (eigener Server) · fremd %d %s" % (code[1], len(urls), len(pyo), len(fremd), fremd[:3]))
        c.close()
    if IPY:
        from lab_keys import ensure_lab, CHROME, kill_sessions
        import run as R
        base, root = ensure_lab(os.environ.get("DIGICHEM_LAB_URL", "http://127.0.0.1:1"))
        b2 = p.chromium.launch(executable_path=CHROME)
        for src in IPY:
            kill_sessions(base)
            name = "fremd_%d_%s" % (int(time.time()), os.path.basename(src)); shutil.copy(src, os.path.join(root, name))
            c = b2.new_context(viewport={"width": 1400, "height": 900}); urls = []
            c.on("request", lambda r: urls.append(r.url)); pg = c.new_page()
            pg.goto(base + "/lab/tree/" + name + "?reset")
            pg.wait_for_selector(".jp-NotebookPanel:not(.lm-mod-hidden) .jp-Cell", state="attached", timeout=120000); pg.wait_for_timeout(1500)
            R.palette(pg, "Run All Cells")
            fr = None
            for _ in range(120):
                pg.wait_for_timeout(500)
                fr = next((f for f in pg.frames if f.query_selector(".l-app[data-bereit]")), None) if pg.frames else None
                if fr: break
            pg.wait_for_timeout(8000)
            fremd = sorted({u[:90] for u in urls if not LOCAL.match(u)})
            row("L %s" % os.path.basename(src)[:22], bool(fr) and not fremd and selbsttest(pg, fr),
                "Leser im Rahmen %s · %d Anfragen · fremd %d %s" % (bool(fr), len(urls), len(fremd), fremd[:3]))
            c.close(); kill_sessions(base)
        b2.close()
    b.close()
print("R5-FREMDHOSTS OK (%d Zeilen)" % len(rows) if not fails else "R5-FREMDHOSTS FAIL: %s" % ", ".join(fails))
sys.exit(1 if fails else 0)
