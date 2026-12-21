"""Stufe 9i (21.12.2026, Werkstatt N) — stufe9i-leser: die Wahl der Genauigkeit fällt weg (Sase 21.12.), der Konto-Link meldet 'anmelden'.
    python3 tests/regress/leser_r17.py [--dist dist]
Lokal = lesen.html über 127.0.0.1 (wie am PC, mit allem); Gast = über den Namen leser.test (→ 127.0.0.1); Webseite = Rahmen mit {digiLernen}.
  R1  Einstellungen: kein Block „Wie genau wird geprüft?“ (de/en; lokal und Gast), keine Wahl Großzügig/Normal/Streng
  R2  alter Wert: steht K.diff = gentle bzw. strict noch im Browser, wird er beim Laden gelöscht und wirkt nicht:
      Toleranz 5e-3 (Sollwert + 0,01 ist „Noch nicht“), Hinweise gibt es auch nach „strict“
  R3  Webseite: {digiLernen} mit genauigkeit gentle/strict ändert nichts (Toleranz 5e-3, Hinweise da), app.lernen merkt keine Genauigkeit
  R4  Fortschrittscode: der vierte Teil ist fest „s“ (eine je Aufgabe); ein alter Code mit „g“/„t“ (oder kürzerem Teil) wird angenommen,
      die Genauigkeit darin wird nicht übernommen (dset bleibt standard oder leer)
  R5  Konto-Link: im Rahmen der Webseite {digiKonto:'anmelden'}; allein ein Link auf /anmelden
  R6  keine Seitenfehler
exit 0 = LESER R17 OK."""
import sys, os, json, glob, base64, hmac, hashlib, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
NB = "sets"; PCKEY = b"digichemjn/progress-code/2026-09"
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
WORTE = ["Wie genau wird geprüft", "How strictly is it checked", "Großzügig", "Streng", "Generous", "Strict"]
AA = """(worte) => { __nbReader.oeffne('aa'); const d = document.querySelector('.l-blatt-aa'); const t = d ? d.textContent : '';
  const r = { da: !!d, treffer: worte.filter(x => t.indexOf(x) >= 0), segs: d ? d.querySelectorAll('[data-v]').length : 0, werte: d ? [...d.querySelectorAll('[data-v]')].map(e => e.getAttribute('data-v')) : [] };
  __nbReader.schliesse(); return r }"""
# erste Übung (t1): Sollwerte aus data-a; Wert = Soll + 0,01 (innerhalb von gentle 2e-2, außerhalb von standard 5e-3)
SOLL = """() => { const t = document.querySelector('.nbrw-task[data-task="t1"]'); const a = JSON.parse(atob(t.getAttribute('data-a'))); return a.f.map(x => [x[1], x[2]]) }"""
STAND = """(k) => { const t = document.querySelector('.nbrw-task[data-task="t1"]'), sicht = e => !!e && e.getClientRects().length > 0;
  const hb = t.querySelector('.nbrw-hintbtn'); let diff = null, lern = null, dset = null; try { diff = localStorage.getItem(k + '.diff'); lern = localStorage.getItem(k + '.app.lernen'); dset = localStorage.getItem(k + '.dset.t1') } catch (e) {}
  return { st: t.getAttribute('data-st'), hint: sicht(hb), diff: diff, lern: lern, dset: dset } }"""
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); port = srv.server_address[1]
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    def url(host, lang="de", hsh=""): return "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s%s" % (host, port, tv, NB, v, lang, hsh)
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
        def kontext(lang="de"):
            ctx = b.new_context(viewport={"width": 1366, "height": 768}, locale="de-DE" if lang == "de" else "en-US", color_scheme="dark")
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://leser.test", "http://127.0.0.1", "data:", "blob:")) else r.abort())
            return ctx
        def auf(ctx, u, wo):
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(wo + ": " + str(e)[:160])); pg.goto(u, wait_until="load"); pg.wait_for_timeout(2400); return pg
        def eingeben(fr, werte):
            fr.evaluate("() => __nbReader.geh('k1', 'uebung')"); fr.wait_for_timeout(300)
            inp = fr.locator('.nbrw-task[data-task="t1"] input.nbrw-input')
            for i, x in enumerate(werte):
                if i < inp.count(): inp.nth(i).fill(x)
            fr.locator('.nbrw-task[data-task="t1"] .nbrw-check').first.click(); fr.wait_for_timeout(500)
        K = "digichemjn.%s.reader" % NB
        # R1 Einstellungen
        r1 = []
        for host, wer in (("127.0.0.1", "lokal"), ("leser.test", "Gast")):
            for lang in ("de", "en"):
                ctx = kontext(lang); pg = auf(ctx, url(host, lang, "#k1"), "R1 %s %s" % (wer, lang)); a = pg.evaluate(AA, WORTE); ctx.close()
                r1.append((a["da"] and not a["treffer"] and not ({"gentle", "strict"} & set(a["werte"])), "%s %s: %s" % (wer, lang, "Treffer %s" % a["treffer"] if a["treffer"] else "ohne Genauigkeit")))
        row("R1", all(x[0] for x in r1), " · ".join(x[1] for x in r1))
        # R2 alter Wert im Browser
        r2 = {}
        for alt in ("gentle", "strict"):
            ctx = kontext(); pg = auf(ctx, url("127.0.0.1", "de", "#k1"), "R2 " + alt)
            pg.evaluate("([k, v]) => localStorage.setItem(k + '.diff', v)", [K, alt]); pg.reload(wait_until="load"); pg.wait_for_timeout(2400)
            soll = pg.evaluate(SOLL); eingeben(pg, ["%g" % (x[0] + 0.01) for x in soll]); s = pg.evaluate(STAND, K)
            r2[alt] = (s, soll); ctx.close()
        g, t = r2["gentle"][0], r2["strict"][0]
        row("R2", g["diff"] is None and t["diff"] is None and g["st"] == "wrong" and t["hint"],
            "diff=gentle → gelöscht %s, Soll+0,01 → %s · diff=strict → gelöscht %s, Hinweis-Knopf %s" % (g["diff"] is None, g["st"], t["diff"] is None, t["hint"]))
        # R3 Webseite
        r3 = {}
        for alt in ("gentle", "strict"):
            ctx = kontext(); base = "http://127.0.0.1:%d" % port
            lern = {"rechnen": True, "code": True, "genauigkeit": alt, "thema": "dark", "sprache": "de", "vorschlag": False, "konto": True}
            body = APP % (url("127.0.0.1"), json.dumps(lern))
            ctx.route(base + "/_app.html", lambda r, *_a, body=body: r.fulfill(status=200, content_type="text/html", body=body))
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append("R3: " + str(e)[:160])); pg.goto(base + "/_app.html", wait_until="load"); pg.wait_for_timeout(2600)
            fr = pg.frames[1]; soll = fr.evaluate(SOLL); eingeben(fr, ["%g" % (x[0] + 0.01) for x in soll]); s = fr.evaluate(STAND, K)
            r3[alt] = s; ctx.close()
        lg = r3["gentle"]["lern"] or ""; ls_ = r3["strict"]["lern"] or ""
        row("R3", r3["gentle"]["st"] == "wrong" and r3["strict"]["hint"] and lg and "genauigkeit" not in lg and "genauigkeit" not in ls_,
            "gentle: Soll+0,01 → %s · strict: Hinweis-Knopf %s · app.lernen %s" % (r3["gentle"]["st"], r3["strict"]["hint"], lg or "-"))
        # R4 Fortschrittscode
        ctx = kontext(); pg = auf(ctx, url("127.0.0.1", "de", "#k1"), "R4")
        soll = pg.evaluate(SOLL); eingeben(pg, ["%g" % x[0] for x in soll]); st0 = pg.evaluate(STAND, K)
        def aa_knopf(text):
            pg.evaluate("(t) => { if (!document.querySelector('.l-blatt-aa')) __nbReader.oeffne('aa'); const b = [...document.querySelectorAll('.l-blatt-aa button')].find(x => x.textContent.trim() === t); b && b.click() }", text); pg.wait_for_timeout(400)
        aa_knopf("Fortschrittscode zeigen")
        code = pg.evaluate("() => { const p = document.querySelector('.l-blatt-aa .l-pcode'); return p ? p.textContent.trim() : '' }")
        teile = base64.urlsafe_b64decode(code + "=" * (-len(code) % 4)).decode().split("|") if code else []
        n = len(teile[1]) if len(teile) > 2 else 0
        vierter = teile[3] if len(teile) > 4 else None
        def signiert(body): return base64.urlsafe_b64encode((body + "|" + hmac.new(PCKEY, body.encode(), hashlib.sha256).hexdigest()[:8]).encode()).decode().rstrip("=")
        alt_ok = []
        for d in ("g" * n, "t" * n, "g"):
            alt_code = signiert("|".join(teile[:3] + [d])) if teile else ""
            pg.evaluate("(c) => { const i = document.querySelector('.l-blatt-aa input.l-eingabe'); i.value = c }", alt_code)
            aa_knopf("Aus Code wiederherstellen")
            m = pg.evaluate("() => { const m = document.querySelector('.l-blatt-aa .l-meldung'); return m ? [m.className, m.textContent.trim()] : null }")
            s = pg.evaluate(STAND, K)
            alt_ok.append((bool(m) and "l-ok" in m[0] and s["st"] == "solved" and s["dset"] in (None, "standard"), "„%s…“ → %s, t1 %s, dset %s" % (d[:3], m[1] if m else "-", s["st"], s["dset"])))
        ctx.close()
        row("R4", st0["st"] == "solved" and vierter == "s" * n and n > 0 and all(x[0] for x in alt_ok),
            "Code: vierter Teil „%s“ (%d Aufgaben) · alte Codes: %s" % (vierter, n, " · ".join(x[1] for x in alt_ok)))
        # R5 Konto-Link
        ctx = kontext(); pg = auf(ctx, url("leser.test", "de", "#k1"), "R5 allein")
        href = pg.evaluate("() => { const a = document.querySelector('.l-gast-hin a'); return a ? a.getAttribute('href') : null }"); ctx.close()
        ctx = kontext(); base = "http://127.0.0.1:%d" % port
        body = APP % (url("127.0.0.1"), json.dumps({"rechnen": True, "code": True, "genauigkeit": "standard", "thema": "dark", "sprache": "de", "vorschlag": False, "konto": False}))
        ctx.route(base + "/_app.html", lambda r, *_a, body=body: r.fulfill(status=200, content_type="text/html", body=body))
        pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append("R5: " + str(e)[:160])); pg.goto(base + "/_app.html", wait_until="load"); pg.wait_for_timeout(2600)
        fr = pg.frames[1]; fr.evaluate("() => { const a = document.querySelector('.l-gast-hin a'); a && a.click() }"); pg.wait_for_timeout(400)
        konto = pg.evaluate("() => window.__m.filter(x => x && x.digiKonto).map(x => x.digiKonto)"); ctx.close()
        row("R5", href == "/anmelden" and konto == ["anmelden"], "allein: href %s · im Rahmen: %s" % (href, konto))
        b.close()
    row("R6", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("LESER R17 OK" if not fails else "LESER R17 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
