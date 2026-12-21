"""Runde 6 Leser (10.12.2026, Werkstatt N; P6 angepasst an stufe9i.1 21.12.; Sase: „wenn der inhalt mittig ist und die quellen etc rechts davon angepinnt sind“) —
DER LESER NUTZT DIE GANZE BREITE, KOPF DER APP. Ein Test je Punkt, im Rahmen einer kleinen Ersatz-App (gleiche Herkunft, nur hier im
Test erzeugt, keine Datei in dist/):
    python3 tests/regress/leser_r6.py [--dist dist]
  P1 Inhalt mittig: freie Fläche links (vom Inhaltsverzeichnis) und rechts (bis zum Fensterrand) höchstens 12 % der Breite verschieden
     (1366, 1920, 2560 px)
  P2 Quellen rechts angepinnt: die Randnotiz „Quelle“ steht rechts neben ihrem Absatz, Oberkante höchstens 12 px daneben
  P3 Stand jeder Übung im Inhaltsverzeichnis (Kreis/Haken bei „Übung 1“ und „Programmieraufgabe 1“)
  P4 Kopf der App: auf {digiKopfApp} blendet der Leser seinen Kopf aus und antwortet {digiKopfAppOk}
  P5 Knöpfe im Kopf der App: {digiLeserOeffne} 'suche' öffnet das Blatt; 'inhalt' lässt das Verzeichnis stehen (Stufe 7: kein Einklappen mehr);
     'aa' öffnet nichts mehr (Runde 12, Sase 12.12.: „Aa“ ganz weg)
  P6 nichts läuft sichtbar über: Wörter nur für Screenreader (.l-sr, .l-wort) sind unsichtbar (clip-path); stufe9i.1: sie werden
     im 1-px-Kasten abgeschnitten (overflow:clip, so sind sie gedacht) und machen die Seite nicht breiter (das prüft leser_r18)
  P7 Handy (390 px): die Abbildung geht von Rand zu Rand
  P8 kein „Kapitel 1 von 5“ sichtbar (Kopf, über dem Titel)
  P9 keine Seitenfehler, nichts quer zu scrollen
exit 0 = LESER R6 OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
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
APP = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>App (Test)</title><style>html,body{margin:0;height:100%%}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style>
<iframe class="lesen" src="%s"></iframe><script>window.ant=[];addEventListener('message',function(e){if(e.data&&typeof e.data==='object')ant.push(Object.keys(e.data)[0])});
function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
GEO = r"""() => { const sicht = e => e && e.offsetParent !== null && e.getBoundingClientRect().width > 1 && getComputedStyle(e).visibility !== 'hidden';
  const s = [...document.querySelectorAll('.l-seite')].find(x => x.offsetParent); const r = e => e.getBoundingClientRect();
  const teile = [...s.querySelectorAll('.l-kap-kopf, .l-text > *, .l-tor > *, .l-rand > *')].filter(e => sicht(e) && !e.classList.contains('l-anker'));
  const L = Math.min(...teile.map(e => r(e).left)), R = Math.max(...teile.map(e => r(e).right));
  const nav = document.querySelector('.l-inhalt'), navR = sicht(nav) && getComputedStyle(nav).display !== 'none' ? r(nav).right : 0;
  const q = [...s.querySelectorAll('.l-rand')].find(e => sicht(e) && /Quelle|Source/.test(e.textContent));
  let p = q && q.previousElementSibling; while (p && (p.classList.contains('l-rand') || !sicht(p))) p = p.previousElementSibling;
  const qi = q && [...q.children].find(c => sicht(c) && /Quelle|Source/.test(c.textContent));
  const st = [...document.querySelectorAll('.l-inhalt .l-unter-a')].filter(b => /Übung|Exercise|Programmier|Coding/.test(b.textContent)).map(b => !!b.querySelector('.l-toc-st, [class*=st]') && b.hasAttribute('data-l-st'));
  const ueber = [...document.querySelectorAll('.l-sr, .l-wort')].filter(e => { const c = getComputedStyle(e); return c.clipPath === 'none' && c.clip === 'auto' && !/(hidden|clip)/.test(c.overflowX + c.overflowY) && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) && e.textContent.trim(); }).length;   // stufe9i.1: nur sichtbarer Überlauf zählt
  const kap = [...document.querySelectorAll('body *')].filter(e => sicht(e) && e.children.length === 0 && /Kapitel\s+\d+\s+von\s+\d+|Chapter\s+\d+\s+of\s+\d+/.test(e.textContent)).length;
  const abb = s.querySelector('.l-abb'), kopf = document.querySelector('.l-kopf');
  return {W: innerWidth, links: Math.round(L - navR), rechts: Math.round(innerWidth - R), nav: Math.round(navR),
    quelle: q && p ? {dx: Math.round(r(qi || q).left - r(p).right), dy: Math.round(r(qi || q).top - r(p).top)} : null, stand: st, ueber, kap,
    abb: abb ? [Math.round(r(abb).left), Math.round(r(abb).right)] : null, kopf: sicht(kopf), quer: document.documentElement.scrollWidth > innerWidth + 1} }"""
def main():
    nid = "vorlage"; v = json.load(open(os.path.join(DIST, "inhalt", nid, "aktuell.json")))["v"]
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); port = srv.server_address[1]; base = "http://127.0.0.1:%d" % port
    lesen = "%s/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (base, tv, nid, v)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as P:
        b = P.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
        def oeffnen(w, h):
            ctx = b.new_context(viewport={"width": w, "height": h}, color_scheme="dark", locale="de-DE", is_mobile=w < 500, has_touch=w < 500)
            fremd, fehler = [], []
            def gate(route):
                u = route.request.url
                if u.startswith(base + "/_app.html"): return route.fulfill(status=200, content_type="text/html", body=APP % lesen)
                if u.startswith(base + "/") or u.startswith(("data:", "blob:")): return route.continue_()
                fremd.append(u); return route.abort()
            ctx.route("**/*", gate); pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(str(e)))
            pg.goto(base + "/_app.html"); pg.wait_for_timeout(500)
            f = None
            for _ in range(120):
                f = next((x for x in pg.frames if "lesen.html" in x.url), None)
                if f and f.evaluate("() => !!document.querySelector('.l-app[data-bereit]')"): break
                pg.wait_for_timeout(250)
            pg.wait_for_timeout(800); return ctx, pg, f, fehler
        geo = {}
        for w, h in ((1366, 768), (1920, 1080), (2560, 1440)):
            ctx, pg, f, fe = oeffnen(w, h)
            pg.evaluate("() => an({digiKopfApp: true})"); pg.wait_for_timeout(600)
            g = f.evaluate(GEO); g["fehler"] = len(fe); g["ok"] = pg.evaluate("() => ant.includes('digiKopfAppOk')"); geo[w] = g
            if w == 1366:
                blatt = {}
                for was, sel in (("suche", ".l-blatt-suche"), ("aa", ".l-blatt-aa")):
                    pg.evaluate("w => an({digiLeserOeffne: w})", was); pg.wait_for_timeout(500)
                    blatt[was] = f.evaluate("s => !!document.querySelector(s)", sel)
                    pg.evaluate("w => an({digiLeserOeffne: w})", was); pg.wait_for_timeout(300)
                vis = "() => { const n = document.querySelector('.l-inhalt'); return !!n && getComputedStyle(n).display !== 'none' }"
                a0 = f.evaluate(vis); pg.evaluate("() => an({digiLeserOeffne: 'inhalt'})"); pg.wait_for_timeout(400); a1 = f.evaluate(vis)
                pg.evaluate("() => an({digiLeserOeffne: 'inhalt'})"); pg.wait_for_timeout(400); a2 = f.evaluate(vis)
                blatt["inhalt"] = a0 and a1 and a2          # Stufe 7: 'inhalt' tut nichts mehr, das Verzeichnis bleibt
            ctx.close()
        ctx, pg, f, fe = oeffnen(390, 844)
        f.evaluate("() => { const a = [...document.querySelectorAll('.l-seite')].find(x => x.offsetParent).querySelector('.l-abb'); a && a.scrollIntoView({block: 'center'}); }"); pg.wait_for_timeout(400)
        hg = f.evaluate(GEO); hg["fehler"] = len(fe); ctx.close(); b.close()
    G = [geo[w] for w in geo]
    row("P1", all(abs(g["links"] - g["rechts"]) <= .12 * g["W"] for g in G), "frei links/rechts " + ", ".join("%d: %d/%d" % (g["W"], g["links"], g["rechts"]) for g in G))
    row("P2", all(g["quelle"] and g["quelle"]["dx"] > 0 and abs(g["quelle"]["dy"]) <= 12 for g in G), "Quelle neben ihrem Absatz (dx, dy) " + ", ".join("%d: %s" % (g["W"], g["quelle"]) for g in G))
    row("P3", all(g["stand"] and all(g["stand"]) for g in G), "Stand im Inhaltsverzeichnis " + str(G[0]["stand"]))
    row("P4", all(g["ok"] and not g["kopf"] for g in G), "Antwort digiKopfAppOk %s, Kopf des Lesers sichtbar %s" % ([g["ok"] for g in G], [g["kopf"] for g in G]))
    row("P5", blatt.get("suche") and blatt.get("inhalt") and blatt.get("aa") is False, "Knöpfe " + str(blatt))   # Runde 12: aa = False erwartet
    row("P6", all(g["ueber"] == 0 for g in G + [hg]), "überlaufende Screenreader-Wörter " + str([g["ueber"] for g in G + [hg]]))
    row("P7", bool(hg["abb"]) and hg["abb"][0] <= 0 and hg["abb"][1] >= hg["W"], "Handy Abbildung %s von %d" % (hg["abb"], hg["W"]))
    row("P8", all(g["kap"] == 0 for g in G + [hg]), "„Kapitel n von m“ sichtbar " + str([g["kap"] for g in G + [hg]]))
    row("P9", all(g["fehler"] == 0 and not g["quer"] for g in G + [hg]), "Seitenfehler %s, quer %s" % ([g["fehler"] for g in G + [hg]], [g["quer"] for g in G + [hg]]))
    print("FAILURES: " + ", ".join(fails) if fails else "LESER R6 OK"); sys.exit(1 if fails else 0)
if __name__ == "__main__":
    main()
