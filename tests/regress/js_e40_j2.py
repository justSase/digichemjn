"""E40 · JS — J2 LESER IM RAHMEN IN JUPYTER (Werkstatt JS, 2026-10-27).
    python3 tests/regress/js_e40_j2.py <notebook.ipynb> [--envs lab,nb7,vscode] [--pyodide DIR] [--shots DIR]

plan/AUFTRAG.md E40 J2: „Deckblatt → ▶ → Kapitel, Rechenaufgabe bestehen, Kapitel frei, Fortschritt bleibt nach Neuladen,
Code-Aufgabe „im Fenster“ (jsDelivr, wenn online) — in JupyterLab, Notebook 7, VS Code. Test je Umgebung mit Zahl.“
Die Standard-.ipynb (Paket-Zelle, P3) im echten Front-End, Chromium 1400 × 900, frisches Profil je Umgebung:
  lab     JupyterLab 4.6 (eigener Server, eigenes HOME, ohne DIGICHEM_LAB), Run ▸ Run All Cells
  nb7     Notebook 7 (derselbe Server, /notebooks/…), Run ▸ Run All Cells
  vscode  NACHBAU (kein code-server mit Jupyter-Erweiterung hier, docs/UMGEBUNGEN.md): die Ausgabe der Zelle aus einem echten
          Kernel (ohne DIGICHEM_LAB) in EINEM Webview-iframe fremden Ursprungs, Seite `body.vscode-dark` mit
          `--vscode-editor-background` — so zeichnet VS Code Ausgaben; dort steht kein Rahmen, der Leser startet direkt
Zeilen je Umgebung (X = L | N | V):
  (R4 22.11.2026: kein Deckblatt, kein ▶ — X1 = Leser an der Lesestelle, X2 = Inhalt → Kapitel 1; behauptete bisher Deckblatt → ▶)
  X1 Deckblatt   Run All → Leser bereit (Lab/NB7: `iframe[data-digichemjn-rahmen]`, darin `.nbrw` Ansicht cover) in ms
  X2 ▶ Kapitel   ▶ → Ansicht doc; Klick im Inhaltsverzeichnis auf Kapitel 1 (Daten: kapitel[n=1]) → seine Überschrift im Fenster
  X3 Rechnen     t1 mit den Werten aus data-a → solved; Fortschritt 0 → 1; das Kapitel, das auf t1 wartet
                 (`[data-nbrw-gate="calc:t1"]`), sichtbar und nicht mehr locked
  X4 Code        Programmieraufgabe t1, Lösung aus den Daten (`script[data-nbrw-daten]`, code[].loesung) → ▶ Im Fenster →
                 „✓“ in s; Pyodide von `cdn.jsdelivr.net` (ohne Netz dorthin: Route auf eine lokale Kopie derselben
                 Fassung, --pyodide oder DIGICHEM_PYODIDE_DIR — die Zeile sagt „nachgebildet“)
  X5 Neuladen    Seite neu laden (Lab/NB7 + Run All; VS Code: Webview neu), ▶: t1 + Code t1 solved, Fortschritt wie vorher,
                 Kapitel nach t1 sichtbar
  X6 pruefe()    (nur Lab/NB7) eigene Zelle `pruefe("t2")` mit der Lösung → im Fenster Code t2 solved, Fortschritt 3,
                 ohne Neuladen (localStorage-Ereignis, gleicher Ursprung)
Gegenprobe v1.85 (`efc2b15`): alles grün (gemessen 27.10.) — der Leser im Rahmen (P3) trägt das schon; dieser Test ist der
Wächter für E40 (P1 nimmt die Ladung, P2 den Wortlaut, C1 den Rahmen). Owner: JS. exit 0 = REGRESS-JS-E40-J2 OK."""
import sys, os, re, json, time, shutil, tempfile, threading, functools, base64, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "toolkit"))
if __name__ != "__main__":
    raise ImportError("js_e40_j2 is a stand-alone script")
A = sys.argv[1:]
if not A or A[0].startswith("--"):
    raise SystemExit(__doc__)
NB = os.path.abspath(A[0])
ENVS = (A[A.index("--envs") + 1] if "--envs" in A else "lab,nb7,vscode").split(",")
PYO = A[A.index("--pyodide") + 1] if "--pyodide" in A else os.environ.get("DIGICHEM_PYODIDE_DIR", "")
SHOTS = A[A.index("--shots") + 1] if "--shots" in A else None
CHROME = os.environ.get("DIGICHEM_CHROME") or "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"
CDN = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"
os.environ.pop("DIGICHEM_LAB", None)          # the standard path (run.py sets DIGICHEM_LAB=1 for the Lab suites)
ROWS, FAILS = [], []


def row(k, ok, det, info=False):
    ROWS.append(k); print("%-4s %s  %s" % (k, "INFO" if info else ("ok  " if ok else "RED "), det)); sys.stdout.flush()
    if not ok and not info:
        FAILS.append(k)


def online():
    import urllib.request
    try:
        urllib.request.urlopen(CDN + "pyodide.js", timeout=6).read(64); return True
    except Exception:
        return False


ONLINE = online()


def pyo_dir():
    for d in (PYO, os.path.join(PYO, "0.27.7") if PYO else ""):
        if d and os.path.exists(os.path.join(d, "pyodide.js")):
            return d
    return None


def route_cdn(ctx):
    """No network to jsDelivr: the same version from a local copy, under jsDelivr's address (the reader's URL stays)."""
    if ONLINE:
        return "jsDelivr online"
    d = pyo_dir()
    if not d:
        return None

    def h(route):
        f = route.request.url.split("/full/", 1)[1].split("?")[0]
        p = os.path.join(d, f)
        if not os.path.isfile(p):
            return route.fulfill(status=404, body="not found")
        ct = ("application/wasm" if f.endswith(".wasm") else "application/javascript" if f.endswith((".js", ".mjs"))
              else "application/json" if f.endswith(".json") else "application/octet-stream")
        route.fulfill(path=p, headers={"content-type": ct, "access-control-allow-origin": "*"})
    ctx.route(CDN + "**", h)
    return "jsDelivr nachgebildet (Route → %s)" % d


# ---- in the reader's document --------------------------------------------------------------------------------
# R4 (22.11.2026, neuer Leser ohne Deckblatt; Lesestelle statt ▶): „view“ = 'doc', sobald der Leser steht (behauptete bisher:
# data-nbrw-view cover → doc nach ▶); Fortschritt = gelöste / alle Aufgaben aus __nbReader.tasks() (behauptete bisher: .nbrw-xp-t);
# Kapitel hinter t1 = eigene Seite: offen = Tor data-st open und Seite data-offen=1 (behauptete bisher: Tor sichtbar)
ST = r"""() => { var q = function (s) { return document.querySelector(s); }, w = q('.nbrw.l-app');
  var g = q('[data-nbrw-gate="calc:t1"]'), c = q('[data-kind=code][data-task=t1]'), c2 = q('[data-kind=code][data-task=' + (window.__j2c2 || 't2') + ']'), t = q('.nbrw-task[data-task=t1]');
  var vis = function (e) { if (!e) return false; var r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 2 && r.height > 2 && s.display !== 'none' && s.visibility !== 'hidden'; };
  var ts = window.__nbReader ? __nbReader.tasks() : null, gs = g && g.closest('.l-seite');
  return {view: w && w.hasAttribute('data-bereit') ? 'doc' : 'cover', t1: t && t.getAttribute('data-st'), c1: c && c.getAttribute('data-st'),
          c2: c2 && c2.getAttribute('data-st'), gate: g ? (g.getAttribute('data-st') || 'hidden') : null,
          gvis: !!(g && g.getAttribute('data-st') === 'open' && gs && gs.getAttribute('data-offen') === '1'),
          xp: ts ? ts.filter(function (x) { return x.st === 'solved'; }).length : null, of: ts ? ts.length : null}; }"""
# R4: Kapitel 1 = Seite k1; im Fenster = ihre Überschrift im sichtbaren Teil des Lesers (behauptete bisher: Anker in .nbrw-win)
CHAP1 = r"""() => { var w = document.querySelector('.nbrw.l-app'), e = document.querySelector('.l-seite[data-seite=k1]:not([hidden]) h1');
  if (!w || !e) return null; var r = e.getBoundingClientRect(), wr = w.getBoundingClientRect();
  var top = Math.max(wr.top, 0), bot = Math.min(wr.bottom, innerHeight);
  return {inwin: r.top >= top - 2 && r.top < bot - 20, title: e.innerText.trim().slice(0, 60), id: 'k1', dy: Math.round(r.top - top)}; }"""
# R4: der Eintrag „Kapitel 1“ im Inhalt (Spalte links; schmaler: Blatt über „Inhalt“) — behauptete bisher: a[href] in .nbrw-win
TOC1 = r"""() => { var vis = function (e) { var r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
  var a = [].filter.call(document.querySelectorAll('.l-inhalt .l-toc > li:not(.l-neben-li) > .l-toc-a'), vis)[0];
  if (!a) { __nbReader.oeffne('inhalt'); a = document.querySelector('.l-blatt .l-toc > li:not(.l-neben-li) > .l-toc-a'); }
  if (!a) return null; a.setAttribute('data-j2', 'k1'); return 'k1'; }"""
SOL = r"""() => { var s = document.querySelector('script[data-nbrw-daten]'), d = s ? JSON.parse(s.textContent) : (window.DIGICHEMJN && window.DIGICHEMJN.daten);
  if (!d) return null; var out = {}; (d.code || []).forEach(function (c) { var l = c.loesung && c.loesung.code; out[c.task] = l ? (l.en || l) : null; }); return out; }"""


C2 = ["t2"]                                       # R5: the second coding task of this notebook


def steps(F, pg, tag, can_pruefe, rerun, shot=None):
    """F() → the reader's frame (re-evaluated); rerun(pg) → after a reload the reader again; returns nothing (rows)."""
    S = lambda js: F().evaluate(js)
    st0 = S(ST)
    # X2 (R4: kein ▶ mehr) Einführung → Inhalt → Kapitel 1 im Fenster
    S("() => __nbReader.geh('einf')"); pg.wait_for_timeout(400)
    st = S(ST)
    k1 = S(TOC1)                                   # the contents list's entry for chapter 1, as a reader clicks it
    if k1:
        F().click('[data-j2=k1]'); pg.wait_for_timeout(900)
    ch = S(CHAP1)
    row(tag + "2", st["view"] == "doc" and bool(k1) and bool(ch and ch["inwin"]),
        "▶ → Ansicht %s · Inhalt → Kapitel 1 „%s“ im Fenster %s (%s px unter der Oberkante)" % (
            st["view"], ch and ch["title"], ch and ch["inwin"], ch and ch["dy"]))
    # X3 calc t1
    S("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(300)
    a = S("() => JSON.parse(atob(document.querySelector('.nbrw-task[data-task=t1]').getAttribute('data-a')))")
    S("() => document.querySelector('.nbrw-task[data-task=t1]').scrollIntoView({block: 'center'})")
    for x in a.get("f", []):
        F().fill('.nbrw-task[data-task=t1] .nbrw-input[data-f="%s"]' % x[0], str(x[1]))
    if a.get("c") is not None:                     # R5: t1 is a choice (Start) — the right option, as a reader clicks it
        S("() => document.querySelectorAll('.nbrw-task[data-task=t1] input[type=radio]')[%d].click()" % a["c"])
    F().click(".nbrw-task[data-task=t1] .nbrw-check"); pg.wait_for_timeout(600)
    s3 = S(ST)
    row(tag + "3", st0["gate"] == "locked" and s3["t1"] == "solved" and s3["xp"] == (st0["xp"] or 0) + 1 and s3["gvis"] and s3["gate"] != "locked",
        "t1 %s · Fortschritt %s → %s / %s · Kapitel nach t1: %s → %s (sichtbar %s)" % (
            s3["t1"], st0["xp"], s3["xp"], s3["of"], st0["gate"], s3["gate"], s3["gvis"]))
    # X4 code t1 in the window
    sol = S(SOL) or {}
    # R5: the second coding task is the next one after t1 (Start: t3 — behauptete bisher: immer t2)
    C2[0] = next((k for k in sorted(sol, key=lambda k: int(k[1:]) if k[1:].isdigit() else 99) if k != "t1"), "t2")
    S("() => { window.__j2c2 = %r; }" % C2[0])
    sel = "[data-kind=code][data-task=t1]"
    S("() => __nbReader.geh('k1', 'code')"); pg.wait_for_timeout(300)
    S("() => document.querySelector('%s').scrollIntoView({block: 'center'})" % sel)
    F().fill(sel + " .nbrw-ta", sol.get("t1") or "")
    t0 = time.time(); F().click(sel + " .nbrw-run")
    try:
        F().wait_for_function("() => { var f = document.querySelector('%s .nbrw-fb'), r = document.querySelector('%s .nbrw-runst');"
                              " return /\\u2713/.test(f && f.textContent || '') || !!(r && r.getAttribute('data-off')); }" % (sel, sel), timeout=120000)
    except Exception:
        pass
    dt = time.time() - t0
    fb = S("() => [(document.querySelector('%s .nbrw-fb') || {}).textContent, (document.querySelector('%s .nbrw-runst') || {}).textContent]" % (sel, sel))
    s4 = S(ST)
    row(tag + "4", (fb[0] or "").startswith("✓") and s4["c1"] == "solved" and s4["xp"] == s3["xp"] + 1,
        "Lösung aus den Daten %s · ▶ Im Fenster → %r in %.1f s (%s) · Code t1 %s · Fortschritt %s" % (
            "da" if sol.get("t1") else "FEHLT", (fb[0] or "")[:40], dt, CDNSAY, s4["c1"], s4["xp"]))
    if shot:
        pg.screenshot(path=shot)
    # X6 pruefe() in a cell of its own (Jupyter only) — before the reload, live
    if can_pruefe:
        s6 = can_pruefe(sol.get(C2[0]) or "")
        row(tag + "6", s6 is not None and s6["c2"] == "solved" and s6["xp"] == s4["xp"] + 1,
            ("eigene Zelle pruefe(\"%s\") → im Fenster Code %s" % (C2[0], C2[0])) + " %s, Fortschritt %s → %s (ohne Neuladen)" % (
                s6 and s6["c2"], s4["xp"], s6 and s6["xp"]))
        s4 = s6 or s4
    # X5 reload
    t0 = time.time(); rerun(pg); dt = time.time() - t0
    pg.wait_for_timeout(600)                       # R4: kein Deckblatt mehr (behauptete bisher: neue Seite → Deckblatt → ▶)
    s5 = S(ST)
    row(tag + "5", s5["t1"] == "solved" and s5["c1"] == "solved" and s5["xp"] == s4["xp"] and s5["gvis"] and s5["gate"] != "locked",
        "neu geladen (%.1f s): t1 %s · Code t1 %s · Fortschritt %s / %s (vorher %s) · Kapitel nach t1 %s, sichtbar %s" % (
            dt, s5["t1"], s5["c1"], s5["xp"], s5["of"], s4["xp"], s5["gate"], s5["gvis"]))


# ---- Jupyter (Lab, Notebook 7) ---------------------------------------------------------------------------------
def jupyter(b, base, root, ui):
    tag = {"lab": "L", "nb7": "N"}[ui]
    name = "j2_%s_%d.ipynb" % (ui, int(time.time() * 1000) % 100000)
    nb = json.load(open(NB, encoding="utf-8"))
    nb["cells"].append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["# pruefe"]})
    json.dump(nb, open(os.path.join(root, name), "w"), ensure_ascii=False)
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    say = route_cdn(ctx)
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
    url = base + ("/lab/tree/" if ui == "lab" else "/notebooks/") + name

    def open_run(first):
        if first:
            pg.goto(url)
        else:
            pg.reload()
        pg.wait_for_selector(".jp-NotebookPanel .jp-Cell", state="attached", timeout=90000)
        if pg.query_selector(".jp-Dialog"):
            pg.keyboard.press("Enter")
        pg.wait_for_function("() => { var i = document.querySelector('.jp-Notebook-ExecutionIndicator'); return !i || i.getAttribute('data-status') === 'idle'; }", timeout=90000)
        pg.wait_for_timeout(1500)
        pg.click(".lm-MenuBar-item:has(.lm-MenuBar-itemLabel:text-is('Run'))")
        it = pg.locator(".lm-Menu-item:has(.lm-Menu-itemLabel:text-is('Run All Cells'))").first
        it.wait_for(state="visible", timeout=8000); it.hover()
        t0 = time.time(); it.click()
        pg.wait_for_function("""() => { var f = document.querySelector('iframe[data-digichemjn-rahmen]'); var d = f && f.contentDocument;
            var p = d && d.querySelector('.nbrw.l-app[data-bereit] .l-seite:not([hidden]) h1');      // R4 (behauptete bisher: ▶ des Deckblatts)
            return !!(p && p.getBoundingClientRect().width > 2); }""", timeout=60000, polling=25)
        return (time.time() - t0) * 1000

    F = lambda: pg.query_selector("iframe[data-digichemjn-rahmen]").content_frame()
    try:
        ms = open_run(True)
        st = F().evaluate(ST)
        row(tag + "1", st["view"] == "doc", "%s: Run All → Leser im Rahmen (Lesestelle) %.0f ms · Ansicht %s · Fortschritt %s / %s" % (
            {"lab": "JupyterLab", "nb7": "Notebook 7"}[ui], ms, st["view"], st["xp"], st["of"]))
    except Exception as e:
        row(tag + "1", False, "BAD kein Leser im Rahmen: %s" % str(e)[:100]); ctx.close(); return

    def pruefe(code):
        cells = pg.query_selector_all(".jp-NotebookPanel .jp-CodeCell")
        last = cells[-1]
        last.click(); pg.keyboard.press("Escape"); pg.keyboard.press("Enter")
        pg.keyboard.press("Control+a"); pg.keyboard.insert_text(code + "\npruefe(\"%s\")\n" % C2[0])
        pg.keyboard.press("Shift+Enter")
        try:
            F().wait_for_function("() => { var c = document.querySelector('[data-kind=code][data-task=%s]'); return !!(c && c.getAttribute('data-st') === 'solved'); }" % C2[0], timeout=30000)
        except Exception:
            pass
        return F().evaluate(ST)

    def rerun(p):
        open_run(False)

    steps(F, pg, tag, pruefe, rerun, shot=os.path.join(SHOTS, "E40-J2-%s.png" % ui) if SHOTS else None)
    row(tag + "e", not errs or all("schema" in e for e in errs), "Seitenfehler %d%s" % (len(errs), (" %s" % errs[:2]) if errs else ""), info=True)
    ctx.close()


# ---- VS Code (rebuilt) ----------------------------------------------------------------------------------------
def kernel_html():
    """The cell's output as VS Code gets it: a real kernel (no DIGICHEM_LAB), the text/html of every display."""
    from jupyter_client.manager import start_new_kernel
    nb = json.load(open(NB, encoding="utf-8"))
    src = "".join(next(c for c in nb["cells"] if c["cell_type"] == "code")["source"])
    home = tempfile.mkdtemp(prefix="js-e40-j2-")
    env = {k: v for k, v in os.environ.items() if not k.startswith("DIGICHEM")}
    env.update(HOME=home, VSCODE_PID="1")
    km, kc = start_new_kernel(kernel_name="python3", env=env, cwd=home)
    try:
        mid = kc.execute(src); outs = []
        while True:
            m = kc.get_iopub_msg(timeout=300)
            if m["parent_header"].get("msg_id") != mid:
                continue
            if m["msg_type"] in ("display_data", "execute_result"):
                outs.append(m["content"]["data"].get("text/html", ""))
            if m["msg_type"] == "status" and m["content"]["execution_state"] == "idle":
                break
    finally:
        km.shutdown_kernel(now=True); shutil.rmtree(home, ignore_errors=True)
    return "".join(outs), len(outs)


def vscode(b):
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h, n = kernel_html()
    d = tempfile.mkdtemp(prefix="js-e40-j2-vs-")
    open(os.path.join(d, "webview.html"), "w", encoding="utf-8").write(
        "<!doctype html><html><head><meta charset=utf-8><style>:root{--vscode-editor-background:#1f1f1f;--vscode-editor-foreground:#cccccc}"
        "body{margin:0;padding:0 8px;background:#1f1f1f;color:#ccc}</style></head><body class='vscode-dark' data-vscode-theme-kind='vscode-dark'>"
        "<div class='output_container'><div class='output' id='out0'>%s</div></div></body></html>" % h)
    srv = [ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)) for _ in range(2)]
    for s in srv:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    web = "http://localhost:%d/webview.html" % srv[1].server_address[1]           # the webview: an origin of its own
    open(os.path.join(d, "editor.html"), "w").write(
        "<!doctype html><meta charset=utf-8><body style='margin:0;background:#1f1f1f'><div style='height:60px;color:#ccc;font:13px sans-serif;padding:8px'>"
        "Vorlage.ipynb — VS Code (Nachbau)</div><iframe id=wv src='%s' style='display:block;width:100%%;height:calc(100vh - 60px);border:0'></iframe></body>" % web)
    ctx = b.new_context(viewport={"width": 1400, "height": 900}, color_scheme="light")
    global CDNSAY
    CDNSAY = route_cdn(ctx) or "kein Pyodide"
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
    t0 = time.time()
    pg.goto("http://127.0.0.1:%d/editor.html" % srv[0].server_address[1])
    F = lambda: pg.query_selector("#wv").content_frame()
    try:
        F().wait_for_function("() => { var p = document.querySelector('.nbrw.l-app[data-bereit] .l-seite:not([hidden]) h1'); return !!(p && p.getBoundingClientRect().width > 2); }", timeout=30000)
        ms = (time.time() - t0) * 1000
        st = F().evaluate(ST)
        th = F().evaluate("() => [document.querySelector('.nbrw.l-app').getAttribute('data-nbrw-host'), document.querySelector('.nbrw.l-app').getAttribute('data-nbrw-theme'), document.querySelectorAll('iframe[data-digichemjn-rahmen]').length]")
        row("V1", st["view"] == "doc" and th[2] == 0, "VS Code (Nachbau, %d Ausgaben aus dem Kernel, Webview fremden Ursprungs): Seite → Leser %.0f ms · "
            "Ansicht %s · kein Rahmen (%d) · Host %s, Thema %s" % (n, ms, st["view"], th[2], th[0], th[1]))
    except Exception as e:
        row("V1", False, "BAD kein Leser: %s" % str(e)[:100]); ctx.close(); return

    def rerun(p):
        p.reload()
        F().wait_for_function("() => !!document.querySelector('.nbrw.l-app[data-bereit]')", timeout=30000)
        p.wait_for_timeout(500)
    steps(F, pg, "V", None, rerun, shot=os.path.join(SHOTS, "E40-J2-vscode.png") if SHOTS else None)
    row("Ve", not errs, "Seitenfehler %d%s" % (len(errs), (" %s" % errs[:2]) if errs else ""), info=True)
    ctx.close()
    for s in srv:
        s.shutdown()


CDNSAY = ""


def main():
    global CDNSAY
    from playwright.sync_api import sync_playwright
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
    if not ONLINE and not pyo_dir():
        row("P0", False, "BAD jsDelivr nicht erreichbar und keine lokale Pyodide 0.27.7 (--pyodide DIR / DIGICHEM_PYODIDE_DIR)")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        if "lab" in ENVS or "nb7" in ENVS:
            from lab_keys import ensure_lab
            base, root = ensure_lab("http://127.0.0.1:1")      # own server: the one of run.py has DIGICHEM_LAB=1
            for ui in ("lab", "nb7"):
                if ui in ENVS:
                    CDNSAY = "jsDelivr online" if ONLINE else "jsDelivr nachgebildet"
                    jupyter(b, base, root, ui)
        if "vscode" in ENVS:
            vscode(b)
        b.close()
    print("REGRESS-JS-E40-J2 OK" if not FAILS else "FAILURES: " + ", ".join(FAILS))
    sys.exit(1 if FAILS else 0)


main()
