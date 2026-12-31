"""E40 Tor (Hauptwerkstatt, 2026-10-28) — AUFGABEN IM LESER BESTEHEN (lesen.html aus dist/, Pyodide vom eigenen Server).
    python3 tests/regress/leser_aufgaben.py [<notebook.ipynb>] [--dist dist] [--pyodide DIR] [--langs en,de]

plan/AUFTRAG.md E40 Tests: „neu leser_aufgaben: Rechen- und Code-Aufgabe bestehen (Pyodide lokal aus dist), Fortschritt nach
Neuladen“. lesen.html der Vorlage (dist/huelle/<TV>/lesen.html?nb=…&v=…), ein http-Server über dist/; Pyodide liegt nicht in
dist/ (14 MB) — der Server liefert /pyodide/<PYV>/ aus --pyodide bzw. DIGICHEM_PYODIDE_DIR, wie der eigene Server (E37)
es tut (manifest.pyodide = "/pyodide/<PYV>/"). Kein fremder Host erlaubt (jede andere Anfrage abgebrochen, gezählt).
Je Sprache, frisches Profil, Chromium 1400 × 900:
  A1 ▶ → Dokument; Rechenaufgabe t1 mit den Werten aus data-a → solved, Fortschritt +1, Kapitel hinter t1 offen
  A2 Code-Aufgabe t1, Lösung aus den Daten → ▶ Im Fenster → „✓“ (Sekunden), solved, Fortschritt +1; Pyodide von /pyodide/
  A3 Neuladen → ▶: t1 + Code t1 solved, Fortschritt gleich, Kapitel offen
  A4 fremde Hosts = 0
Owner: Hauptwerkstatt. exit 0 = LESER-AUFGABEN OK."""
import sys, os, json, re, glob, time, threading, functools, http.server, socketserver
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None):
    return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
PYO = opt("--pyodide", os.environ.get("DIGICHEM_PYODIDE_DIR", ""))
LANGS = opt("--langs", "en,de").split(",")
NB = next((x for x in A if x.endswith(".ipynb")), None)
CHROME = os.environ.get("DIGICHEM_CHROME") or "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"
rows, fails = [], []


def row(n, ok, det):
    rows.append(n); print("%-14s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok:
        fails.append(n)


# R4 (22.11.2026, neuer Leser ohne Deckblatt): „view“ = 'doc', sobald der Leser steht (behauptete bisher: data-nbrw-view
# cover → doc nach ▶); Fortschritt = gelöste Aufgaben aus __nbReader.tasks() (behauptete bisher: Zähler .nbrw-xp-t);
# das Kapitel hinter t1 ist eine eigene Seite: offen = Tor data-st open und Seite data-offen=1 (behauptete bisher: Tor sichtbar)
ST = r"""() => { var q = function (s) { return document.querySelector(s); }, w = q('.nbrw.l-app');
  var g = q('[data-nbrw-gate="calc:t1"]'), c = q('[data-kind=code][data-task=t1]'), t = q('.nbrw-task[data-task=t1]');
  var vis = function (e) { if (!e) return false; var r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 2 && r.height > 2 && s.display !== 'none'; };
  var xp = window.__nbReader ? __nbReader.tasks().filter(function (x) { return x.st === 'solved'; }).length : null;
  var gs = g && g.closest('.l-seite');
  return {view: w && w.hasAttribute('data-bereit') ? 'doc' : 'cover', t1: t && t.getAttribute('data-st'), c1: c && c.getAttribute('data-st'),
          gate: g ? (g.getAttribute('data-st') || 'hidden') : null, gvis: !!(g && g.getAttribute('data-st') === 'open' && gs && gs.getAttribute('data-offen') === '1'), xp: xp}; }"""
SOL = r"""() => { var s = document.querySelector('script[data-nbrw-daten]'), d = s ? JSON.parse(s.textContent) : (window.DIGICHEMJN && window.DIGICHEMJN.daten);
  if (!d) return null; var c = (d.code || []).filter(function (x) { return x.task === 't1'; })[0]; var l = c && c.loesung && c.loesung.code;
  return l ? (l.en || l) : null; }"""


def pyo_dir():
    for d in (PYO, os.path.join(PYO, "0.27.7") if PYO else ""):
        if d and os.path.isfile(os.path.join(d, "pyodide.js")):
            return d
    return None


def serve(pyo):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def translate_path(self, path):
            m = re.match(r"^/pyodide/[^/]+/(.*)$", path.split("?")[0])
            if m and pyo:
                return os.path.join(pyo, m.group(1))
            return super().translate_path(path)
        def guess_type(self, path):
            return "application/wasm" if path.endswith(".wasm") else super().guess_type(path)
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST))
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def main():
    if NB:
        md = json.load(open(NB, encoding="utf-8"))["metadata"]["digichemjn"]
        nid, v, tv = md["id"], md["version"], md["toolkit"]
    else:
        nid = "sets"      # n2 (27.12.2026): the template keeps no progress since 1.94
        v = json.load(open(os.path.join(DIST, "inhalt", nid, "aktuell.json")))["v"]
        tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    pyo = pyo_dir()
    if not pyo:
        row("A0", False, "BAD keine lokale Pyodide (--pyodide DIR / DIGICHEM_PYODIDE_DIR)")
    srv = serve(pyo); port = srv.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as P:
        b = P.chromium.launch(executable_path=CHROME)
        for lang in LANGS:
            ctx = b.new_context(viewport={"width": 1400, "height": 900})
            foreign, pyreq = [], []
            def gate(route):
                u = route.request.url
                if u.startswith("http://127.0.0.1:%d/" % port):
                    if "/pyodide/" in u:
                        pyreq.append(u)
                    return route.continue_()
                if u.startswith(("data:", "blob:")):
                    return route.continue_()
                foreign.append(u); return route.abort()
            ctx.route("**/*", gate)
            pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
            url = "http://127.0.0.1:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (port, tv, nid, v, lang)
            pg.goto(url); pg.wait_for_selector("html[data-nbl=bereit]", timeout=30000)
            pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=30000); pg.wait_for_timeout(600)
            s0 = pg.evaluate(ST)
            pg.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(400)     # R4: kein ▶ mehr (behauptete bisher: ▶ des Deckblatts)
            a = pg.evaluate("() => JSON.parse(atob(document.querySelector('.nbrw-task[data-task=t1]').getAttribute('data-a')))")
            pg.evaluate("() => document.querySelector('.nbrw-task[data-task=t1]').scrollIntoView({block: 'center'})")
            for x in a.get("f", []):
                pg.fill('.nbrw-task[data-task=t1] .nbrw-input[data-f="%s"]' % x[0], str(x[1]))
            if a.get("c") is not None:             # R5: t1 is a choice (Start) — the right option, as a reader clicks it
                pg.evaluate("(k) => document.querySelectorAll('.nbrw-task[data-task=t1] input[type=radio]')[k].click()", a["c"])
            pg.click(".nbrw-task[data-task=t1] .nbrw-check"); pg.wait_for_timeout(600)
            s1 = pg.evaluate(ST)
            row("A1 %s Rechnen" % lang, s1["view"] == "doc" and s1["t1"] == "solved" and s1["xp"] == (s0["xp"] or 0) + 1
                and s0["gate"] == "locked" and s1["gvis"] and s1["gate"] != "locked",
                "t1 %s · Fortschritt %s → %s · Kapitel nach t1 %s → %s" % (s1["t1"], s0["xp"], s1["xp"], s0["gate"], s1["gate"]))
            sol = pg.evaluate(SOL) or ""
            sel = "[data-kind=code][data-task=t1]"
            pg.evaluate("() => __nbReader.geh('k1', 'code')"); pg.wait_for_timeout(300)
            pg.evaluate("() => document.querySelector('%s').scrollIntoView({block: 'center'})" % sel)
            pg.fill(sel + " .nbrw-ta", sol)
            t0 = time.time(); pg.click(sel + " .nbrw-run")
            try:
                pg.wait_for_function("() => { var f = document.querySelector('%s .nbrw-fb'), r = document.querySelector('%s .nbrw-runst');"
                                     " return /\\u2713/.test(f && f.textContent || '') || !!(r && r.getAttribute('data-off')); }" % (sel, sel),
                                     timeout=120000)
            except Exception:
                pass
            dt = time.time() - t0
            fb = pg.evaluate("() => (document.querySelector('%s .nbrw-fb') || {}).textContent || ''" % sel)
            s2 = pg.evaluate(ST)
            row("A2 %s Code" % lang, fb.startswith("✓") and s2["c1"] == "solved" and s2["xp"] == s1["xp"] + 1 and bool(pyreq),
                "Lösung %s · ▶ → %r in %.1f s · Code t1 %s · Fortschritt %s · Pyodide-Anfragen /pyodide/ %d" % (
                    "da" if sol else "FEHLT", fb[:30], dt, s2["c1"], s2["xp"], len(pyreq)))
            pg.reload(); pg.wait_for_selector("html[data-nbl=bereit]", timeout=30000)
            pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=30000); pg.wait_for_timeout(600)
            s3 = pg.evaluate(ST)
            row("A3 %s Neuladen" % lang, s3["t1"] == "solved" and s3["c1"] == "solved" and s3["xp"] == s2["xp"] and s3["gate"] != "locked",
                "t1 %s · Code t1 %s · Fortschritt %s (vorher %s) · Kapitel %s" % (s3["t1"], s3["c1"], s3["xp"], s2["xp"], s3["gate"]))
            row("A4 %s Hosts" % lang, not foreign, "fremde Anfragen %d%s" % (len(foreign), (" %s" % foreign[:2]) if foreign else ""))
            ctx.close()
        b.close()
    srv.shutdown()
    print("LESER-AUFGABEN OK" if not fails else "FAILURES: " + ", ".join(fails))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
