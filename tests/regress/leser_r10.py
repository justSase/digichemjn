"""Runde 10 (11.12.2026, Werkstatt N; Sase 00:43/01:29) — stufe5-leser. Ein Test je Punkt; der Leser aus dist/ in einer kleinen
Ersatz-App (gleiche Herkunft, nur im Test, mit {digiKopfApp} wie in der App 3x):
    python3 tests/regress/leser_r10.py [--dist dist] [--nb vorlage] [--root .]
  T1  Fließtext mittig in der Breite der Kästen: Mitte jedes Absatzes = Mitte der breiten Blöcke (≤ 1 px), bei 1366, 1920, 2560
  T3  Englischer Titel „Introduction to digi Notebooks“ in den Quellen (de.txt-Schlüssel, _setup.py, card_facts.py, toolkit/build/notebook.py)
  T5  Repositorium https://github.com/justSase/digichemjn in den fünf Fach-Notebooks
  T6  Vorlage: Autor:in und Zitat als Platzhalter (Quelle); im Leser stehen Autor:innen und Zitieren als grau „noch offen“
  T8a „Quellen und Lizenz“: kein Wert im Kasten ragt über seine Zelle hinaus, auch bei 761, 1000 px und größter Schrift; der Kasten
      schneidet nichts ab (overflow sichtbar)
  T8b Seitenende ruhig: kein Scroll-Anchoring, kein Weiterreichen des Rollens an die App (Wurzel des Lesers); am Ende rollen, 3 s
      beobachten: scrollY und Höhe bleiben gleich
  T9  Unter dem Inhalt höchstens 48 px Leerraum (am PC); eine kurze Seite (Fazit der Vorlage, 1920 × 1080) ist nicht länger als das
      Fenster (vorher hing die unsichtbare Ansage für Screenreader 25 px unter jeder Seite)
  T10 Gemerkte Stelle „Über dieses Notebook“ oder #einf in der Adresse → der Leser öffnet im Kapitel 1; ein Sprung zu „einf“ geht weiter
  T11 Handy: Fußnoten-Ziffer trifft man 16 px neben ihrer Mitte noch (oder die direkt benachbarte Fußnote); Formeln ragen nicht über den Rand
  T12 keine Seitenfehler (Schutz)
  T13 Schnittstelle Werkstatt A (stufe5-app): {digiKopfApp:true, unten:false} blendet am Handy die Leiste des Lesers aus;
      {zurueck:'schreibtisch'} zeigt oben im Inhalt „‹ Schreibtisch“, ein Klick schickt {digiZurueck:'schreibtisch'} an die App
exit 0 = LESER R10 OK."""
import sys, os, json, glob, re, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(A[A.index("--root") + 1]) if "--root" in A else os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
NB = A[A.index("--nb") + 1] if "--nb" in A else "vorlage"
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
REPO = "https://github.com/justSase/digichemjn"; EN = "Introduction to digi Notebooks"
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
<script>window.__m=[];addEventListener('message',e=>window.__m.push(e.data));function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
BREIT = ".l-abb, :is(.l-text,.l-tor,.l-teil) > .l-formel, .l-merk, .l-begriffe, .l-tab-box, .l-karte, .l-kap-kopf, .l-ende, .l-steckbrief"
MITTE = r"""breit => { const s = [...document.querySelectorAll('.l-seite')].find(x => x.offsetParent); if (!s) return null;
  const sicht = e => e.offsetParent !== null && e.getBoundingClientRect().width > 2;
  const b = [...s.querySelectorAll(breit)].filter(sicht).map(e => e.getBoundingClientRect()); if (!b.length) return null;
  const m0 = (Math.min(...b.map(r => r.left)) + Math.max(...b.map(r => r.right))) / 2;
  const t = [...s.querySelectorAll(':is(.l-text,.l-tor,.l-teil) > :is(p.l-lt, ul, ol)')].filter(sicht).map(e => e.getBoundingClientRect());
  return t.length ? Math.round(Math.max(...t.map(r => Math.abs((r.left + r.right) / 2 - m0)))) : null }"""
def quelltext():
    lies = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, f)) else ""
    t3 = {"de.txt": "en: %s\nde: Einführung in digi Notebooks\n" % EN in lies("notebooks/start-here/chapters/de.txt"),
          "_setup": 'title="%s"' % EN in lies("notebooks/start-here/chapters/_setup.py"), "card_facts": '"name": ["%s"' % EN in lies("toolkit/card_facts.py"),
          "build": ("('>%s</li>'" % EN) in lies("toolkit/build/notebook.py") and "('>Sets</li>', '>Mengen</li>')" in lies("toolkit/build/notebook.py")}
    fach = ["notebooks/%s/chapters/_setup.py" % n for n in ("complex-numbers", "ml-llm-ai", "intro-modeling", "sets", "start-here")]
    t5 = [f for f in fach if 'repo="%s"' % REPO not in lies(f)]
    vl = lies("notebooks/vorlage/chapters/_setup.py"); t6 = 'authors=["… enter the authors …"]' in vl and "Samuel Wiese" not in vl
    return t3, t5, t6
def main():
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); base = "http://127.0.0.1:%d" % srv.server_address[1]
    HASH = {"x": ""}
    def lesen(nb):
        vv = json.load(open(os.path.join(DIST, "inhalt", nb, "aktuell.json")))["v"]
        return "%s/huelle/%s/lesen.html?nb=%s&v=%s&lang=de%s" % (base, tv, nb, vv, HASH["x"])
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
        def oeffnen(w, h, lernen=None, nb=NB, handy=False, init=None):
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE", color_scheme="dark", is_mobile=handy, has_touch=handy)
            if init: ctx.add_init_script(init)
            def gate(route):
                u = route.request.url
                if u.startswith(base + "/_app.html"): return route.fulfill(status=200, content_type="text/html", body=APP % lesen(nb))
                if u.startswith(base + "/") or u.startswith(("data:", "blob:")): return route.continue_()
                return route.abort()
            ctx.route("**/*", gate)
            pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:160])); pg.goto(base + "/_app.html"); f = None
            for _ in range(120):
                f = next((x for x in pg.frames if "lesen.html" in x.url), None)
                if f and f.evaluate("() => !!document.querySelector('.l-app[data-bereit]')"): break
                pg.wait_for_timeout(250)
            pg.evaluate("() => an({digiKopfApp: true})")
            if lernen: pg.evaluate("m => an(m)", {"digiLernen": lernen})
            pg.wait_for_timeout(700); return ctx, pg, f
        # T1 Mitte
        t1 = {}
        for w, h in ((1366, 768), (1920, 1080), (2560, 1440)):
            ctx, pg, f = oeffnen(w, h, {"rechnen": False, "code": False}); m = 0
            for sid in ["einf"] + ["k%d" % i for i in range(1, 15)] + ["fazit", "quellen"]:
                f.evaluate("s => __nbReader.geh(s)", sid); pg.wait_for_timeout(200)
                if f.evaluate("() => __nbReader.seite()") != sid: continue
                d = f.evaluate(MITTE, BREIT)
                if d is not None: m = max(m, d)
            t1[w] = m; ctx.close()
        row("T1", all(x <= 1 for x in t1.values()), {"größte Abweichung der Mitte (px)": t1})
        t3, t5, t6q = quelltext()
        row("T3", all(t3.values()), t3)
        row("T5", not t5, {"ohne Repositorium": t5})
        # T6 + T8a: Quellen der Vorlage (Platzhalter) und Umbruch im Kasten
        Q = r"""() => { const q = document.querySelector('.l-seite[data-seite=quellen]'); const sb = q && q.querySelector('.l-steckbrief'); if (!sb) return null;
          const lg = document.querySelector('.nbrw.l-app').getAttribute('data-nbrw-lang') || 'de';
          const t = e => { const c = e.cloneNode(true); c.querySelectorAll('[data-nbrw-l]').forEach(x => { if (x.getAttribute('data-nbrw-l') !== lg) x.remove() }); return c.textContent.replace(/\s+/g, ' ').trim() };
          const feld = n => { const d = [...sb.querySelectorAll('dt')].find(x => t(x) === n); return d ? [t(d.nextElementSibling), d.nextElementSibling.classList.contains('l-offen')] : null };
          const ueber = [...sb.querySelectorAll('dd')].map(d => { const r = d.getBoundingClientRect(); let m = r.right; d.querySelectorAll('*').forEach(x => { const z = x.getBoundingClientRect(); if (z.width) m = Math.max(m, z.right) }); return [t(d.previousElementSibling), Math.round(m - r.right), d.scrollWidth - d.clientWidth] }).filter(x => x[1] > 1 || x[2] > 1);
          return {autor: feld('Autor:innen'), zitat: feld('Zitieren als'), ueber, overflow: getComputedStyle(sb).overflow} }"""
        t8 = {}
        for w, h, schrift in ((761, 900, None), (1000, 800, None), (1366, 768, "4"), (1920, 1080, None)):
            ctx, pg, f = oeffnen(w, h)
            if schrift: f.evaluate("s => document.querySelector('.nbrw.l-app').setAttribute('data-schrift', s)", schrift)
            f.evaluate("() => __nbReader.geh('quellen')"); pg.wait_for_timeout(400)
            r = f.evaluate(Q) or {}; t8[w] = {"ueber": r.get("ueber"), "overflow": r.get("overflow")}
            if w == 1366: t6l = r
            ctx.close()
        row("T6", t6q and (t6l.get("autor") or [0, 0])[1] is True and (t6l.get("zitat") or [0, 0])[1] is True,
            {"Quelle Platzhalter": t6q, "Autor:innen": t6l.get("autor"), "Zitieren als": (t6l.get("zitat") or [""])[0][:30]})
        row("T8a", all(x["ueber"] == [] and x["overflow"] == "visible" for x in t8.values()), t8)
        # T8b Seitenende
        ctx, pg, f = oeffnen(1920, 1080)
        f.evaluate("() => __nbReader.geh('quellen')"); pg.wait_for_timeout(400)
        st = f.evaluate("() => { const r = getComputedStyle(document.documentElement); return [r.overflowAnchor, r.overscrollBehaviorY] }")
        pg.mouse.move(960, 600)
        for _ in range(25): pg.mouse.wheel(0, 500); pg.wait_for_timeout(40)
        reihe = []
        for _ in range(30): reihe.append(f.evaluate("() => [Math.round(scrollY), document.documentElement.scrollHeight]")); pg.wait_for_timeout(100)
        ctx.close()
        row("T8b", st == ["none", "none"] and len({tuple(x) for x in reihe}) == 1, {"Wurzel": st, "Ende": reihe[0], "verschieden": len({tuple(x) for x in reihe})})
        # T9 Leerraum unten
        ctx, pg, f = oeffnen(1366, 768); pb = f.evaluate("() => parseFloat(getComputedStyle(document.querySelector('.l-lesen')).paddingBottom)"); ctx.close()
        ctx, pg, f = oeffnen(1920, 1080, nb="vorlage"); f.evaluate("() => __nbReader.geh('fazit')"); pg.wait_for_timeout(400)
        kurz = f.evaluate("() => document.documentElement.scrollHeight - innerHeight"); ctx.close()
        row("T9", pb <= 48 and kurz <= 0, {"Leerraum unten (px)": pb, "kurze Seite: über das Fenster (px)": kurz})
        # T10 Start
        ID = NB
        init = "try{localStorage.setItem('digichemjn.%s.reader.ort', JSON.stringify({seite:'einf',kapitel:null,abschnitt:'text',zeit:Date.now()}))}catch(e){}" % ID
        ctx, pg, f = oeffnen(1366, 768, init=init); s0 = f.evaluate("() => __nbReader.seite()")
        f.evaluate("() => __nbReader.geh('einf')"); pg.wait_for_timeout(300); s1 = f.evaluate("() => __nbReader.seite()")
        schl = f.evaluate("() => Object.keys(localStorage).filter(k => /ort/.test(k))"); ctx.close()
        HASH["x"] = "#einf"; ctx, pg, f = oeffnen(1366, 768); s2 = f.evaluate("() => __nbReader.seite()"); ctx.close(); HASH["x"] = ""
        row("T10", s0 == "k1" and s1 == "einf" and s2 == "k1", {"beim Öffnen": s0, "mit #einf": s2, "Sprung zu einf": s1, "Schlüssel": schl[:2]})
        # T13 Schnittstelle A
        ctx, pg, f = oeffnen(390, 844, handy=True); pg.evaluate("() => an({digiKopfApp: true, unten: false})"); pg.wait_for_timeout(300)
        unten = f.evaluate("() => { const u = document.querySelector('.l-unten'); return u ? getComputedStyle(u).display : 'fehlt' }"); ctx.close()
        ctx, pg, f = oeffnen(1366, 768); pg.evaluate("() => an({digiKopfApp: true, zurueck: 'schreibtisch'})"); pg.wait_for_timeout(300)
        zk = f.evaluate("() => { const b = document.querySelector('.l-inhalt .l-zur-app'); return b && b.offsetParent ? b.innerText.trim() : null }")
        if zk: f.click(".l-inhalt .l-zur-app"); pg.wait_for_timeout(300)
        msg = [m for m in pg.evaluate("() => window.__m") if isinstance(m, dict) and "digiZurueck" in m]; ctx.close()
        row("T13", unten == "none" and zk == "Schreibtisch" and any(m.get("digiZurueck") == "schreibtisch" for m in msg), {"Leiste am Handy": unten, "Knopf": zk, "an die App": msg[:2]})
        # T11 Handy: alle Notebooks im dist
        tf, tq = [], []
        for nb in sorted(os.listdir(os.path.join(DIST, "inhalt"))):
            ctx, pg, f = oeffnen(390, 844, {"rechnen": False, "code": False}, nb=nb, handy=True)
            for sid in ["einf"] + ["k%d" % i for i in range(1, 15)] + ["fazit", "quellen"]:
                f.evaluate("s => __nbReader.geh(s)", sid); pg.wait_for_timeout(150)
                if f.evaluate("() => __nbReader.seite()") != sid: continue
                r = f.evaluate(r"""() => { const s = [...document.querySelectorAll('.l-seite')].find(x => x.offsetParent);
                  const fn = [...s.querySelectorAll('a.nbr-nbjump')].filter(a => a.offsetParent).map(a => { a.scrollIntoView({block: 'center'}); const r = a.getBoundingClientRect(), cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2;
                    const hit = (x, y) => { const e = document.elementFromPoint(x, y); return !!(e && (e === a || a.contains(e) || e.closest('a.nbr-nbjump'))) };   // direkt daneben eine zweite Fußnote: sie teilen sich die Fläche
                    return hit(cx + 16, cy) && hit(cx - 16, cy) && hit(cx, cy + 16) && hit(cx, cy - 16) });
                  const breit = [...s.querySelectorAll('.l-formel svg')].filter(e => e.getBoundingClientRect().right > innerWidth + 1).length;
                  return {fn, breit} }""")
                tf += r["fn"]; tq += [(nb, sid)] * r["breit"]
            ctx.close()
        row("T11", tf and all(tf) and not tq, {"Fußnoten": len(tf), "davon groß genug": sum(tf), "Formeln über den Rand": tq[:5]})
        b.close()
    row("T12", not fehler, fehler[:3])
    if fails: print("FAILURES: " + ", ".join(fails)); sys.exit(1)
    print("LESER R10 OK")
if __name__ == "__main__":
    main()
