"""Runde 7 (10.12.2026, Werkstatt N; Sase: „Lösung zeigen erst nach dem letzten Hinweis“ — „ja klingt nice“) — DIE LÖSUNG HINTER
DEN HINWEISEN IM LESER. Ein Test je Punkt, „sets“ aus dist/ (n2, 27.12.2026: vorher die Vorlage; sie merkt sich seit 1.94 keinen Fortschritt, R3 prüft aber das Merken) in einer kleinen Ersatz-App (gleiche Herkunft, nur im Test):
    python3 tests/regress/leser_loesung.py [--dist dist]
  R1 Aufgabe mit Hinweisen: „Lösung zeigen“ ist NICHT in der Seite (nicht nur versteckt); an seiner Stelle steht „Erst die Hinweise ansehen.“
  R2 vorher kein Knopf; nach dem letzten Hinweis ist er da, der Satz weg; ein Klick zeigt die Lösung
  R3 Neuladen merkt den Stand (wie der Fortschritt): nach 1 von 2 Hinweisen bleibt der Knopf weg, nach allen ist er da
  R4 vorher kein Knopf; eine gelöste Aufgabe zeigt ihn, auch ohne Hinweise
  R5 stufe9i (21.12.2026): keine Wahl der Genauigkeit mehr — auch nach {digiLernen} mit genauigkeit „strict“ gibt es Hinweise,
     „Lösung zeigen“ kommt erst danach (vorher: streng = keine Hinweise, Knopf gleich da)
  R6 keine Seitenfehler (Schutz)
exit 0 = LESER LÖSUNG OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
rows, fails = [], []
def row(n, ok, det):
    rows.append(n); print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
APP = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>App (Test)</title>
<style>html,body{margin:0;height:100%%}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style><iframe class="lesen" src="%s"></iframe>
<script>function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
ZUST = r"""k => { const t = document.querySelector('.nbrw-task[data-task=' + k + ']'); if (!t) return null;
  const sb = t.querySelector('.nbrw-solbtn'), sz = t.querySelector('.l-sol-zu'), hb = t.querySelector('.nbrw-hintbtn');
  return {knopf: !!sb, sichtbar: !!(sb && sb.offsetParent), satz: sz ? sz.textContent.trim() : null, hinweise: !!(hb && !hb.hidden),
          loesung: (() => { const s = t.querySelector('.l-loesung'); return s && !s.hidden ? s.innerText.trim().slice(0, 40) : null })(),
          st: t.getAttribute('data-st')} }"""
def main():
    nid = "sets"; v = json.load(open(os.path.join(DIST, "inhalt", nid, "aktuell.json")))["v"]
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); base = "http://127.0.0.1:%d" % srv.server_address[1]
    lesen = "%s/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (base, tv, nid, v)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as P:
        b = P.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
        ctx = b.new_context(viewport={"width": 1366, "height": 768}, locale="de-DE")
        fehler = []
        def gate(route):
            u = route.request.url
            if u.startswith(base + "/_app.html"): return route.fulfill(status=200, content_type="text/html", body=APP % lesen)
            if u.startswith(base + "/") or u.startswith(("data:", "blob:")): return route.continue_()
            return route.abort()
        ctx.route("**/*", gate)
        def oeffnen(pg):
            pg.goto(base + "/_app.html"); f = None
            for _ in range(120):
                f = next((x for x in pg.frames if "lesen.html" in x.url), None)
                if f and f.evaluate("() => !!document.querySelector('.l-app[data-bereit]')"): break
                pg.wait_for_timeout(250)
            pg.wait_for_timeout(600); return f
        pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(str(e)))
        f = oeffnen(pg)
        f.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(400)
        z0 = f.evaluate(ZUST, "t1")
        row("R1", z0 and z0["hinweise"] and not z0["knopf"] and z0["satz"] == "Erst die Hinweise ansehen.", z0)
        for _ in range(6):
            z = f.evaluate(ZUST, "t1")
            if z["knopf"]: break
            f.click(".nbrw-task[data-task=t1] .nbrw-hintbtn"); pg.wait_for_timeout(250)
        z1 = f.evaluate(ZUST, "t1")
        if z1["knopf"]: f.click(".nbrw-task[data-task=t1] .nbrw-solbtn"); pg.wait_for_timeout(300)
        z1b = f.evaluate(ZUST, "t1")
        row("R2", not z0["knopf"] and z1["knopf"] and z1["sichtbar"] and z1["satz"] is None and bool(z1b["loesung"]), [z0["knopf"], z1, z1b["loesung"]])
        # R3: frisches Profil, 1 Hinweis, neu laden → noch kein Knopf; 2. Hinweis, neu laden → Knopf
        ctxr = b.new_context(viewport={"width": 1366, "height": 768}, locale="de-DE"); ctxr.route("**/*", gate)
        pr = ctxr.new_page(); pr.on("pageerror", lambda e: fehler.append(str(e))); fr = oeffnen(pr)
        fr.evaluate("() => __nbReader.geh('k1', 'uebung')"); pr.wait_for_timeout(400)
        fr.click(".nbrw-task[data-task=t1] .nbrw-hintbtn"); pr.wait_for_timeout(300)
        pr.reload(); fr = oeffnen(pr); fr.evaluate("() => __nbReader.geh('k1', 'uebung')"); pr.wait_for_timeout(400)
        z2a = fr.evaluate(ZUST, "t1")
        for _ in range(2):
            fr.click(".nbrw-task[data-task=t1] .nbrw-hintbtn"); pr.wait_for_timeout(300)
        pr.reload(); fr = oeffnen(pr); fr.evaluate("() => __nbReader.geh('k1', 'uebung')"); pr.wait_for_timeout(400)
        z2 = fr.evaluate(ZUST, "t1")
        row("R3", not z2a["knopf"] and bool(z2a["satz"]) and z2["knopf"] and z2["satz"] is None, [z2a["knopf"], z2["knopf"]])
        # R4: t1 lösen (Werte aus data-a), in einem frischen Profil, ohne Hinweise
        ctx2 = b.new_context(viewport={"width": 1366, "height": 768}, locale="de-DE"); ctx2.route("**/*", gate)
        pg2 = ctx2.new_page(); pg2.on("pageerror", lambda e: fehler.append(str(e))); f2 = oeffnen(pg2)
        f2.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg2.wait_for_timeout(400)
        z4a = f2.evaluate(ZUST, "t1")
        a = f2.evaluate("() => JSON.parse(atob(document.querySelector('.nbrw-task[data-task=t1]').getAttribute('data-a')))")
        for x in a.get("f", []):
            f2.fill('.nbrw-task[data-task=t1] .nbrw-input[data-f="%s"]' % x[0], str(x[1]))
        f2.click(".nbrw-task[data-task=t1] .nbrw-check"); pg2.wait_for_timeout(500)
        z4 = f2.evaluate(ZUST, "t1")
        row("R4", not z4a["knopf"] and z4["st"] == "solved" and z4["knopf"], [z4a["knopf"], z4])
        # R5 (stufe9i): „strict“ von der Webseite wirkt nicht mehr → Hinweise da, Knopf erst danach
        ctx3 = b.new_context(viewport={"width": 1366, "height": 768}, locale="de-DE"); ctx3.route("**/*", gate)
        pg3 = ctx3.new_page(); pg3.on("pageerror", lambda e: fehler.append(str(e))); f3 = oeffnen(pg3)
        pg3.evaluate("() => an({digiLernen: {genauigkeit: 'strict'}})"); pg3.wait_for_timeout(600)
        f3.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg3.wait_for_timeout(400)
        z5 = f3.evaluate(ZUST, "t1")
        row("R5", z5["hinweise"] and not z5["knopf"] and bool(z5["satz"]), z5)
        row("R6", not fehler, fehler[:3])
        b.close()
    print("FAILURES: " + ", ".join(fails) if fails else "LESER LÖSUNG OK"); sys.exit(1 if fails else 0)
if __name__ == "__main__":
    main()
