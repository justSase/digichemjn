"""Notebooks v1.91 / Leser (21.12.2026, Werkstatt N) — was der Leser Gästen am Kapitelende und in „So liest du“ sagt.
    python3 tests/regress/leser_r19.py [--dist dist]
Gast = lesen.html über das Netz (leser.test) oder in der Webseite mit {digiLernen} konto:false; am PC = 127.0.0.1.
  G1  Gast, Kapitelende: „Ende von Kapitel n“ und „Ohne Konto sind alle Kapitel offen …“; kein „abgeschlossen“, kein „Du liest ohne
      Übungen“ (de und en)
  G2  am PC unverändert: mit Übungen „Noch eine Übung bis Kapitel n“; mit ausgeschalteten Übungen „Du liest ohne Übungen …“
  G3  „So liest du“ Punkt 2: Gast ohne „überspringe sie“ (allein und in der Webseite nach {digiLernen} konto:false); am PC wie bisher
  G4  keine Seitenfehler
exit 0 = LESER R19 OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
NB = "sets"      # n2 (27.12.2026): vorher start-here; die Einführung hat seit 1.94 keinen Fortschritt und eigene Sätze (untracked_progress.py)
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
APP = """<!doctype html><meta charset="utf-8"><title>App (Test)</title><style>html,body{margin:0;height:100%%}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style>
<iframe src="%s"></iframe><script>var L=%s;addEventListener('message',e=>{if(e.data&&e.data.digiBereit)document.querySelector('iframe').contentWindow.postMessage({digiLernen:L},location.origin)})</script>"""
ENDE = """() => { const e = document.querySelector("section.l-ende[id$='-k1-ende']");
  const h = e ? e.querySelector('h2') : null, p = e ? e.querySelector('.l-ende-s') : null; return { h: h ? h.textContent.trim() : '', p: p ? p.textContent.trim() : '' } }"""
SO2 = "() => { const l = [...document.querySelectorAll('.l-so ol li')][1]; return l ? l.textContent.trim() : '' }"
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    port = serve().server_address[1]; v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    url = lambda host, lang="de": "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s#k1" % (host, port, tv, NB, v, lang)
    from playwright.sync_api import sync_playwright
    fehler, g1, g2, g3 = [], [], {}, {}
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        def seite(u, vor=None):
            ctx = b.new_context(viewport={"width": 1366, "height": 900})
            pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
            if vor: pg.add_init_script(vor)
            pg.goto(u, wait_until="load"); pg.wait_for_timeout(2500); return ctx, pg
        for lang in ("de", "en"):
            ctx, pg = seite(url("leser.test", lang)); pg.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(400)
            e = pg.evaluate(ENDE); pg.evaluate("() => __nbReader.geh('einf')"); pg.wait_for_timeout(400); so = pg.evaluate(SO2); ctx.close()
            ok = (e["h"] in ("Ende von Kapitel 1", "End of chapter 1") and e["p"].startswith(("Ohne Konto sind alle Kapitel offen", "Without an account every chapter is open"))
                  and "ohne Übungen" not in e["p"] and "without exercises" not in e["p"])
            g1.append((ok, "%s: „%s“ / „%s“" % (lang, e["h"], e["p"][:60])))
            g3["gast-" + lang] = so
        ctx, pg = seite(url("127.0.0.1")); pg.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(400)
        g2["mit"] = pg.evaluate(ENDE); pg.evaluate("() => __nbReader.geh('einf')"); pg.wait_for_timeout(400); g3["pc"] = pg.evaluate(SO2); ctx.close()
        ctx, pg = seite(url("127.0.0.1"), "try{localStorage.setItem('digichemjn.%s.reader.rechnen','0');localStorage.setItem('digichemjn.%s.reader.code','0')}catch(e){}" % (NB, NB))
        pg.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(400); g2["ohne"] = pg.evaluate(ENDE); ctx.close()
        # Webseite mit konto:false (Gast kommt per Nachricht)
        ctx = b.new_context(viewport={"width": 1366, "height": 900}); base = "http://127.0.0.1:%d" % port
        body = APP % (url("127.0.0.1"), json.dumps({"rechnen": True, "code": True, "thema": "dark", "sprache": "de", "vorschlag": False, "konto": False}))
        ctx.route(base + "/_app.html", lambda r, *_a, body=body: r.fulfill(status=200, content_type="text/html", body=body))
        pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:150])); pg.goto(base + "/_app.html"); pg.wait_for_timeout(3000)
        fr = pg.frames[1]; fr.evaluate("() => __nbReader.geh('einf')"); pg.wait_for_timeout(400); g3["webseite-gast"] = fr.evaluate(SO2); ctx.close()
        b.close()
    row("G1", all(x[0] for x in g1), " · ".join(x[1] for x in g1))
    row("G2", g2["mit"]["h"].startswith("Noch eine Übung") and g2["ohne"]["p"].startswith("Du liest ohne Übungen"),
        "mit Übungen: „%s“ · ohne Übungen: „%s“" % (g2["mit"]["h"], g2["ohne"]["p"][:40]))
    row("G3", all("überspringe" not in g3[k] and "skip it" not in g3[k] and g3[k] for k in ("gast-de", "gast-en", "webseite-gast")) and "überspringe sie" in g3["pc"],
        " · ".join("%s: „%s“" % (k, x[:55]) for k, x in g3.items()))
    row("G4", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("LESER R19 OK" if not fails else "LESER R19 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
