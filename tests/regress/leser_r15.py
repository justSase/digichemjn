"""Stufe 9g (20.12.2026, Werkstatt N) — stufe9g-leser: Gäste prüfen im Browser, nichts wird gemerkt, die Zeile steht einmal je Notebook.
    python3 tests/regress/leser_r15.py [--dist dist]
Gast = lesen.html allein über das Netz (der Test nimmt den Namen leser.test → 127.0.0.1) oder in der Webseite mit {digiLernen} konto:false.
  P1  Gast prüft: falsche Antwort → „Noch nicht“ (Rückmeldung, data-st wrong); richtige Antwort → gelöst; Hinweise gehen;
      Programmieraufgabe „Ausführen und prüfen“
  P2  nicht gemerkt: kein task./code./hint./eingabe. in localStorage; nach dem Neuladen ist das Ergebnis weg (offen, keine
      Rückmeldung, Felder leer), die Stelle bleibt (gleiche Seite, Rollhöhe ± 60 px)
  P3  keine Ringe, Haken oder Zählungen nach „gelöst“ (kein Ring mit Anteil, kein „fertig“, keine Zählung im Inhalt, keine Pille)
  P4  Webseite: konto:false → nach dem Prüfen kein {digiFortschritt}; konto:true → {digiFortschritt} wie bisher
  P5  die Zeile „Fortschritt und Kurse mit Konto ›“ (9g.1: oder kurz „Mit Konto: Fortschritt ›“) steht genau einmal im Notebook, im Inhalt; am PC (1366) ohne Rollen sichtbar und
      nicht verdeckt; am Handy im Inhalt
  P6  keine Seitenfehler
exit 0 = LESER R15 OK."""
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
<script>window.__m=[];var L=%s;addEventListener('message',e=>{window.__m.push(e.data);if(e.data&&e.data.digiBereit&&L)document.querySelector('iframe').contentWindow.postMessage({digiLernen:L},location.origin)})</script>"""
# richtige Werte der ersten Übung aus der Frage: „Deine persönliche Menge ist A = {…}“ → #A und 2^#A
WERTE = """() => { const t = document.querySelector('.nbrw-task'); const m = /A\\s*=\\s*\\{([^}]*)\\}/.exec(t ? t.closest('[data-abschnitt]').textContent : '');
  if (!m) return null; const n = m[1].split(',').filter(x => x.trim()).length; return [String(n), String(2 ** n)] }"""
STAND = """() => { const t = document.querySelector('.nbrw-task'), r = t && t.querySelector('.l-rueck'), sicht = e => !!e && e.getClientRects().length > 0;
  const ls = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/\\.reader\\.(task|code|hint|eingabe|dset|zahl|gelesen)\\./.test(k)) ls.push(k) } } catch (e) {}
  const hin = [...document.querySelectorAll('.l-gast-hin')];
  return { st: t && t.getAttribute('data-st'), rueck: !!r && !r.hidden && sicht(r) ? r.className : '', felder: t ? [...t.querySelectorAll('input.nbrw-input')].map(i => i.value) : [],
    pruefen: [...document.querySelectorAll('.nbrw-check')].filter(sicht).length, run: [...document.querySelectorAll('.nbrw-run')].map(b => b.textContent.trim()),
    ls: ls, seite: (window.__nbReader && __nbReader.seite()) || '', y: Math.round(scrollY),
    ringe: [...document.querySelectorAll('.l-inhalt .l-ring[data-anteil]')].filter(e => +e.getAttribute('data-anteil') > 0).length + document.querySelectorAll('.l-inhalt .l-fertig').length,
    zaehl: [...document.querySelectorAll('.l-inhalt .l-fort, .l-inhalt .l-fort-s, .l-inhalt .l-balken')].length, pille: t ? (t.closest('.l-karte, [data-st]') || t).querySelector('.l-pille-platz') : null,
    hin: hin.length, hinText: hin.map(h => h.textContent.trim()), hinInhalt: hin.filter(h => h.closest('.l-inhalt')).length } }"""
SICHT = """() => { const a = document.querySelector('.l-gast-hin a'); if (!a) return 'fehlt'; const r = a.getBoundingClientRect();
  if (r.bottom > innerHeight || r.top < 0 || !r.width) return 'außerhalb'; const e = document.elementFromPoint(r.left + Math.min(20, r.width / 2), r.top + r.height / 2);
  return e && (e === a || a.contains(e) || e === a.closest('.l-gast-hin')) ? 'sichtbar' : 'verdeckt von ' + (e ? e.tagName + '.' + e.className : '-') }"""
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); port = srv.server_address[1]
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    def url(host, hsh=""): return "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de%s" % (host, port, tv, NB, v, hsh)
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
        def kontext(w=1366, h=768):
            handy = w < 500
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE", color_scheme="dark", is_mobile=handy, has_touch=handy)
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://leser.test", "http://127.0.0.1", "data:", "blob:")) else r.abort())
            return ctx
        def auf(ctx, u, wo):
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(wo + ": " + str(e)[:160])); pg.goto(u, wait_until="load"); pg.wait_for_timeout(2400); return pg
        def pruefen(fr, werte):
            inp = fr.locator(".nbrw-task input.nbrw-input")
            for i, x in enumerate(werte):
                if i < inp.count(): inp.nth(i).fill(x)
            ch = fr.locator(".nbrw-task .nbrw-check").first
            if ch.count() and ch.is_visible(): ch.click()
            fr.wait_for_timeout(500)
        # P1–P3, P5 (1366): Gast allein
        ctx = kontext(); pg = auf(ctx, url("leser.test", "#k1-uebung"), "P1")
        w = pg.evaluate(WERTE) or ["0", "0"]
        pruefen(pg, ["1", "2"]); s1 = pg.evaluate(STAND)
        hb = pg.locator(".nbrw-task .nbrw-hintbtn").first; hinweis = False
        if hb.count() and hb.is_visible(): hb.click(); pg.wait_for_timeout(200); hinweis = pg.evaluate("() => { const h = document.querySelector('.nbrw-task .l-hinweise'); return !!h && !h.hidden && h.children.length > 0 }")
        pruefen(pg, w); s2 = pg.evaluate(STAND)
        row("P1", "l-no" in s1["rueck"] and s1["st"] == "wrong" and s2["st"] == "solved" and "l-ok" in s2["rueck"] and hinweis and s1["pruefen"] >= 1 and bool(s1["run"]) and all(t == "Ausführen und prüfen" for t in s1["run"]),
            "falsch → %s (%s), Hinweis %s, richtig %s → %s (%s), Prüfen %d, Code %s" % (s1["st"], s1["rueck"].split()[-1] if s1["rueck"] else "-", hinweis, w, s2["st"], s2["rueck"].split()[-1] if s2["rueck"] else "-", s1["pruefen"], sorted(set(s1["run"]))))
        row("P3", s2["ringe"] == 0 and s2["zaehl"] == 0 and (s2["pille"] is None or True) and pg.evaluate("() => [...document.querySelectorAll('.l-pille-platz')].filter(e => e.textContent.trim()).length") == 0,
            "nach „gelöst“: Ringe/Haken %d, Zählungen %d, Pillen mit Text %d" % (s2["ringe"], s2["zaehl"], pg.evaluate("() => [...document.querySelectorAll('.l-pille-platz')].filter(e => e.textContent.trim()).length")))
        sicht = pg.evaluate(SICHT)
        pg.mouse.wheel(0, 10); pg.wait_for_timeout(900); vor = pg.evaluate(STAND)
        pg.reload(wait_until="load"); pg.wait_for_timeout(3000); s3 = pg.evaluate(STAND)
        row("P2", not s2["ls"] and not s3["ls"] and s3["st"] in ("open", None) and not s3["rueck"] and not any(s3["felder"]) and s3["seite"] == vor["seite"] and abs(s3["y"] - vor["y"]) <= 60,
            "localStorage %d Schlüssel; nach dem Neuladen: %s, Rückmeldung %s, Felder %s, Seite %s → %s, y %d → %d" % (len(s3["ls"]), s3["st"], bool(s3["rueck"]), s3["felder"], vor["seite"], s3["seite"], vor["y"], s3["y"]))
        ctx.close()
        ctx = kontext(390, 844); pg = auf(ctx, url("leser.test", "#k1"), "P5 Handy")
        pg.evaluate("() => { const g = [...document.querySelectorAll('.l-unten button')].find(x => /Inhalt/.test(x.textContent)); g && g.click() }"); pg.wait_for_timeout(700)
        sh = pg.evaluate(STAND); sichtH = pg.evaluate(SICHT); ctx.close()
        row("P5", s2["hin"] == 1 and s2["hinInhalt"] == 1 and s2["hinText"][:1] in (["Fortschritt und Kurse mit Konto \u203a"], ["Mit Konto: Fortschritt \u203a"]) and sicht == "sichtbar" and sh["hin"] == 1 and sh["hinInhalt"] == 1 and sichtH == "sichtbar",
            "1366: %d Zeile(n) %s, im Inhalt %d, %s · Handy: %d, im Inhalt %d, %s" % (s2["hin"], s2["hinText"][:1], s2["hinInhalt"], sicht, sh["hin"], sh["hinInhalt"], sichtH))
        # P4: Webseite
        erg = {}
        for name, konto in (("konto:false", False), ("konto:true", True)):
            ctx = kontext(); base = "http://127.0.0.1:%d" % port
            lern = {"rechnen": True, "code": True, "genauigkeit": "standard", "thema": "dark", "sprache": "de", "vorschlag": False, "konto": konto}
            body = APP % (url("127.0.0.1"), json.dumps(lern))
            ctx.route(base + "/_app.html", lambda r, *_a, body=body: r.fulfill(status=200, content_type="text/html", body=body))
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append("P4: " + str(e)[:160])); pg.goto(base + "/_app.html", wait_until="load"); pg.wait_for_timeout(2600)
            fr = pg.frames[1]; fr.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(400)
            n0 = pg.evaluate("() => window.__m.filter(x => x && x.digiFortschritt).length")
            pruefen(fr, ["1", "2"]); pg.wait_for_timeout(1200)
            n1 = pg.evaluate("() => window.__m.filter(x => x && x.digiFortschritt).length"); st = fr.evaluate(STAND)
            erg[name] = (n1 - n0, st["st"], st["pruefen"]); ctx.close()
        row("P4", erg["konto:false"][0] == 0 and erg["konto:false"][1] == "wrong" and erg["konto:true"][0] >= 1 and erg["konto:true"][1] == "wrong",
            " · ".join("%s: nach dem Prüfen %d × digiFortschritt, Stand %s" % (k, e[0], e[1]) for k, e in erg.items()))
        b.close()
    row("P6", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("LESER R15 OK" if not fails else "LESER R15 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
