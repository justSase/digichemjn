"""Stufe 9e (17.12.2026, Werkstatt N) — stufe9e-leser: Leser ohne Konto, und nach dem Neuladen an derselben Stelle.
Der Leser aus dist/ (lesen.html) allein und in einer kleinen Ersatz-App (gleiche Herkunft, nur im Test):
    python3 tests/regress/leser_r14.py [--dist dist]
Allein über das Netz ist man Gast (der Test nimmt dafür den Namen leser.test → 127.0.0.1); am PC selbst (127.0.0.1) wie bisher.
  G1  Gast allein: kein „Prüfen“, kein „Überspringen“; unter jeder Übung und Programmieraufgabe eine Zeile mit Link zur Registrierung
      (/app#registrieren, target _top), im Inhalt statt des Fortschritts dieselbe Zeile; Enter prüft nichts; „Lösung zeigen“ geht
      (nach den Hinweisen) und sagt nichts von „zählt als übersprungen“
  G2  Gast: keine Kapitelsperre (kein Schloss im Inhalt, das letzte Kapitel zeigt seinen Text)
  G3  in der Webseite: {digiLernen} mit konto:false → Gast, kein {digiFortschritt} an die Webseite (auch nach „Lösung zeigen“);
      konto:true und ohne konto (ältere Webseite) → wie bisher: „Prüfen“, Kapitelsperre, {digiFortschritt}
  G4  Programmieraufgabe: als Gast „Ausführen“, mit Konto „Ausführen und prüfen“
  G5  Neuladen: gleiche Seite und ungefähr gleiche Rollhöhe (± 60 px) — allein (Gast und am PC) und in der Webseite (der Rahmen lädt neu,
      ohne Sprung); 1366 und Handy
  G6  ohne localStorage (gesperrt) startet der Leser trotzdem
  G7  keine Seitenfehler
  G8  der Link der Zeile: im Rahmen der Webseite keine Top-Navigation, dafür {digiKonto:'registrieren'} an die Webseite; ohne Rahmen ein
      normaler Link (die Seite wechselt zu /app#registrieren)
exit 0 = LESER R14 OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
NB = "sets"
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
APP = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>App (Test)</title>
<style>html,body{margin:0;height:100%%;overflow:hidden}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style><iframe class="lesen" src="%s"></iframe>
<script>window.__m=[];var L=%s;addEventListener('message',e=>{window.__m.push(e.data);if(e.data&&e.data.digiBereit&&L)an({digiLernen:L})});
function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
ZUSTAND = """() => { const w = document.querySelector('.nbrw'), sicht = e => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  const hin = [...document.querySelectorAll('.l-gast-hin')].filter(sicht), a = hin.map(p => p.querySelector('a'));
  return { bereit: !!w && w.getAttribute('data-bereit') === '1', gast: !!w && w.hasAttribute('data-l-gast'), seite: (window.__nbReader && __nbReader.seite()) || '',
    pruefen: [...document.querySelectorAll('.nbrw-check')].filter(sicht).length, skip: [...document.querySelectorAll('.nbrw-skipbtn')].filter(sicht).length,
    hin: hin.length, hinAufg: hin.filter(p => p.closest('.nbrw-task,.l-code-box,.l-karte,[data-kind]')).length, hinInhalt: hin.filter(p => p.closest('.l-inhalt')).length,
    links: a.filter(x => x && /\\/app#registrieren$/.test(x.getAttribute('href') || '') && x.getAttribute('target') === '_top').length,
    fort: [...document.querySelectorAll('.l-inhalt .l-fort')].filter(sicht).length, schloss: document.querySelectorAll('.l-inhalt .l-gesperrt').length,
    run: [...document.querySelectorAll('.nbrw-run')].map(b => b.textContent.trim()), y: Math.round(scrollY) } }"""
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); port = srv.server_address[1]
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    def url(host, hsh=""): return "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de%s" % (host, port, tv, NB, v, hsh)
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
        def kontext(w=1366, h=768, init=""):
            handy = w < 500
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE", color_scheme="dark", is_mobile=handy, has_touch=handy)
            if init: ctx.add_init_script(init)
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://leser.test", "http://127.0.0.1", "data:", "blob:")) else r.abort())
            return ctx
        def seite(ctx, u, wo):
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(wo + ": " + str(e)[:160]))
            pg.goto(u, wait_until="load"); pg.wait_for_timeout(2200); return pg
        def app(ctx, host, lernen, wo):
            base = "http://%s:%d" % (host, port)
            ctx.route(base + "/_app.html", lambda r: r.fulfill(status=200, content_type="text/html", body=APP % (url(host), json.dumps(lernen))))
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(wo + ": " + str(e)[:160]))
            pg.goto(base + "/_app.html", wait_until="load"); pg.wait_for_timeout(2600); return pg, pg.frames[1]
        LERN = {"rechnen": True, "code": True, "genauigkeit": "standard", "thema": "dark", "sprache": "de", "vorschlag": False}

        # G1 / G2 / G4: Gast allein
        ctx = kontext(); pg = seite(ctx, url("leser.test", "#k1-uebung"), "G1")
        z = pg.evaluate(ZUSTAND)
        # Enter im Feld, dann Hinweise bis zum Ende und „Lösung zeigen“
        inp = pg.locator(".nbrw-task input.nbrw-input").first
        if inp.count(): inp.fill("3"); inp.press("Enter"); pg.wait_for_timeout(300)
        rueck = pg.evaluate("() => [...document.querySelectorAll('.nbrw-task .l-rueck')].filter(e => !e.hidden && e.getClientRects().length).length")
        for _ in range(6):
            hb = pg.locator(".nbrw-task .nbrw-hintbtn").first
            if pg.locator(".nbrw-task .nbrw-solbtn").first.is_visible() or not hb.is_visible(): break
            hb.click(); pg.wait_for_timeout(150)
        sol = pg.locator(".nbrw-task .nbrw-solbtn").first; solOk = False; zaehlt = True
        if sol.count() and sol.is_visible():
            sol.click(); pg.wait_for_timeout(300)
            st = pg.evaluate("() => { const b = document.querySelector('.nbrw-task .l-loesung'); return b && !b.hidden ? b.textContent : '' }")
            solOk = bool(st); zaehlt = "übersprungen" in st
        row("G1", z["bereit"] and z["gast"] and z["pruefen"] == 0 and z["skip"] == 0 and z["hinAufg"] >= 2 and z["hinInhalt"] == 1 and z["links"] == z["hin"] and z["fort"] == 0
            and rueck == 0 and solOk and not zaehlt,
            "Gast %s, Prüfen %d, Überspringen %d, Zeilen %d (Aufgaben %d, Inhalt %d, Link ok %d), Fortschritt %d, Enter prüft %d, Lösung %s, „übersprungen“ %s"
            % (z["gast"], z["pruefen"], z["skip"], z["hin"], z["hinAufg"], z["hinInhalt"], z["links"], z["fort"], rueck, solOk, zaehlt))
        letzt = pg.evaluate("() => { const t = [...document.querySelectorAll('.l-inhalt .l-toc-a')]; return t.length }")
        pg.evaluate("() => __nbReader.geh('k' + document.querySelectorAll('.l-seite[data-seite^=\"k\"]').length)"); pg.wait_for_timeout(500)
        offen = pg.evaluate("() => { const s = [...document.querySelectorAll('.l-seite')].find(x => !x.hidden); const zu = s && s.querySelector('.l-zu-seite'); return { seite: s && s.getAttribute('data-seite'), zu: !!zu && !zu.hidden, offen: s && s.getAttribute('data-offen') } }")
        z2 = pg.evaluate(ZUSTAND)
        row("G2", z2["schloss"] == 0 and not offen["zu"] and offen["offen"] == "1", "Schlösser im Inhalt %d, letzte Seite %s gesperrt %s" % (z2["schloss"], offen["seite"], offen["zu"]))
        gastRun = z["run"]
        ctx.close()
        ctx = kontext(); pg = seite(ctx, url("127.0.0.1", "#k1-code"), "G4"); zl = pg.evaluate(ZUSTAND); ctx.close()
        row("G4", bool(gastRun) and all(t == "Ausführen" for t in gastRun) and bool(zl["run"]) and all(t == "Ausführen und prüfen" for t in zl["run"]) and not zl["gast"],
            "Gast %s · am PC %s" % (sorted(set(gastRun)), sorted(set(zl["run"]))))

        # G3: in der Webseite
        erg = {}
        for name, lern in (("konto:false", dict(LERN, konto=False)), ("konto:true", dict(LERN, konto=True)), ("ohne konto", dict(LERN))):
            ctx = kontext(); pg, fr = app(ctx, "127.0.0.1", lern, "G3 " + name)
            fr.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(400)
            zz = fr.evaluate(ZUSTAND)
            for _ in range(6):
                hb = fr.locator(".nbrw-task .nbrw-hintbtn").first
                if fr.locator(".nbrw-task .nbrw-solbtn").first.is_visible() or not hb.is_visible(): break
                hb.click(); pg.wait_for_timeout(150)
            s = fr.locator(".nbrw-task .nbrw-solbtn").first
            if s.count() and s.is_visible(): s.click()
            pg.wait_for_timeout(1500)
            m = pg.evaluate("() => window.__m.filter(x => x && typeof x === 'object').map(x => Object.keys(x)[0])")
            erg[name] = (zz, m.count("digiFortschritt"), "digiBereit" in m); ctx.close()
        f0, t0, o0 = erg["konto:false"], erg["konto:true"], erg["ohne konto"]
        def konto_ok(e): return not e[0]["gast"] and e[0]["pruefen"] >= 1 and e[0]["schloss"] >= 1 and e[1] >= 1 and e[2] and e[0]["hin"] == 0
        row("G3", f0[0]["gast"] and f0[0]["pruefen"] == 0 and f0[0]["schloss"] == 0 and f0[1] == 0 and f0[2] and konto_ok(t0) and konto_ok(o0),
            " · ".join("%s: Gast %s, Prüfen %d, Schlösser %d, digiFortschritt %d" % (k, e[0]["gast"], e[0]["pruefen"], e[0]["schloss"], e[1]) for k, e in erg.items()))

        # G5: Neuladen
        res = []
        for wo, w, h in (("1366", 1366, 768), ("Handy", 390, 844)):
            for art, host in (("Gast", "leser.test"), ("PC", "127.0.0.1")):
                ctx = kontext(w, h); pg = seite(ctx, url(host, "#k1"), "G5")
                maxy = pg.evaluate("() => document.documentElement.scrollHeight - innerHeight"); ziel = int(min(1400, maxy * 0.6))
                pg.mouse.wheel(0, 10); pg.evaluate("y => scrollTo(0, y)", ziel); pg.wait_for_timeout(900)
                vor = pg.evaluate(ZUSTAND); pg.reload(wait_until="load"); pg.wait_for_timeout(3000); nach = pg.evaluate(ZUSTAND)
                ok = nach["seite"] == vor["seite"] == "k1" and abs(nach["y"] - vor["y"]) <= 60 and vor["y"] > 200
                res.append((ok, "%s %s: %s y %d → %s y %d" % (wo, art, vor["seite"], vor["y"], nach["seite"], nach["y"]))); ctx.close()
            ctx = kontext(w, h); pg, fr = app(ctx, "127.0.0.1", dict(LERN, konto=False), "G5 App")
            fr.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(500)
            maxy = fr.evaluate("() => document.documentElement.scrollHeight - innerHeight"); ziel = int(min(1400, maxy * 0.6))
            fr.evaluate("y => { document.dispatchEvent(new Event('wheel')); scrollTo(0, y) }", ziel); pg.wait_for_timeout(900)
            vor = fr.evaluate(ZUSTAND); pg.reload(wait_until="load"); pg.wait_for_timeout(3200); fr = pg.frames[1]; nach = fr.evaluate(ZUSTAND)
            ok = nach["seite"] == vor["seite"] == "k1" and abs(nach["y"] - vor["y"]) <= 60 and vor["y"] > 200
            res.append((ok, "%s Webseite: %s y %d → %s y %d" % (wo, vor["seite"], vor["y"], nach["seite"], nach["y"]))); ctx.close()
        row("G5", all(r[0] for r in res), " · ".join(r[1] for r in res))

        # G6: localStorage gesperrt
        ctx = kontext(init="Object.defineProperty(window, 'localStorage', { get() { throw new Error('gesperrt') } })")
        pg = seite(ctx, url("leser.test", "#k2"), "G6"); z6 = pg.evaluate(ZUSTAND); ctx.close()
        row("G6", z6["bereit"] and z6["seite"] == "k2", "bereit %s, Seite %s" % (z6["bereit"], z6["seite"]))
        # G8: Link im Rahmen und ohne Rahmen
        ctx = kontext(); pg, fr = app(ctx, "127.0.0.1", dict(LERN, konto=False), "G8 App")
        fr.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(400)
        topVor, frVor = pg.url, fr.url
        lk = fr.locator(".nbrw-task .l-gast-hin a").first
        if lk.count() and lk.is_visible(): lk.click()
        pg.wait_for_timeout(800)
        m8 = pg.evaluate("() => window.__m.filter(x => x && x.digiKonto === 'registrieren').length")
        imRahmen = (m8 == 1 and pg.url == topVor and pg.frames[1].url == frVor); ctx.close()
        ctx = kontext(); pg = seite(ctx, url("leser.test", "#k1-uebung"), "G8 allein")
        lk = pg.locator(".nbrw-task .l-gast-hin a").first
        if lk.count() and lk.is_visible():
            with pg.expect_navigation(timeout=5000): lk.click()
        allein = pg.url.endswith("/app#registrieren"); ctx.close()
        row("G8", imRahmen and allein, "im Rahmen: Nachricht %d, Seite oben gleich %s · allein: %s" % (m8, imRahmen, pg.url.split("/", 3)[-1]))
        b.close()
    row("G7", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("LESER R14 OK" if not fails else "LESER R14 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
