"""Runde 12 (12.12.2026, Werkstatt N; Sase 12.12.) — stufe6-leser, Teil 2. Ein Prüfpunkt je Punkt. Der Leser aus dist/ in einer kleinen
Ersatz-App (gleiche Herkunft, nur im Test; der Rahmen liegt wie in der App unter einem 68-px-Kopf):
    python3 tests/regress/leser_r12.py [--dist dist]
  (Punkt 1, Inhalt am Handy als Seitenpanel: tests/regress/leser_r11.py)
  R2  Knappe Seiten rücken zusammen: Vorlage › Quellen bei 1920 × 1080 passt ganz ins Bild (vorher 157 px darüber), data-l-dicht ist
      gesetzt; eine lange Seite (Komplexe Zahlen k2) bleibt, wie sie ist. Zappelt der Rahmen um Bruchteile, bleibt die Stufe (keine
      Schleife). Handy: keine Formel ragt über den Rand (Mengen k1, Komplexe Zahlen k4)
  R3  „Aa“ ganz weg: im Leser allein (ohne App) kein „Aa“ im Kopf und unten am Handy; die Einstellungen ohne Zeile Schriftgröße;
      in der App kein Einstellungs-Knopf; ein früher gemerkter Wert digi.lesen.schrift = 4 gilt nicht mehr (Stufe 7: kein data-schrift)
  R4  Mengen Kapitel 1: die Formel ist auf Deutsch („die Elemente von M“, „oder“), auf Englisch wie bisher (Quelle notebooks/sets/chapters/c01.py)
  R5  Vorlage: eigenes Feld Katalog-Titel (set_metadata katalog_titel/_de); meta.json „title“ und metadata.digichemjn katalog_titel*
      kommen daraus, das Deckblatt behält „Notebook title“ (Quellen: toolkit/katalog.py, paket.py, chapter_template.py, toolkit/build/notebook.py)
  R6  Ruhiges Seitenende (Sprung in Firefox, Handy):
      a  am Ende nach 1 s Ruhe in 3 s: 0 Rollbewegungen, 0 Höhenänderungen, 0 Nachrichten an die App — PC (Mausrad) und Handy (Wischen),
         auch bei Zoom 80 % (Bruchteil-Pixel)
      b  das Fenster wird am Ende 56 px höher und wieder kleiner (Handy-Leiste): der Text bleibt stehen (0 px)
      c  die Seite wird am Ende kurz 200 px kürzer und dann wieder lang (fremdes Neu-Layout): danach steht der Text wie vorher (0 px)
      d  der Rahmen zappelt um ±0,4 px: --l-vh ist eine ganze Pixelzahl, der Text bewegt sich höchstens 1 px, danach 3 s Ruhe
  R7  keine Seitenfehler
exit 0 = LESER R12 OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver, ast, re
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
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
<style>html,body{margin:0;height:100%%;overflow:hidden}iframe{position:fixed;left:0;right:0;top:%dpx;width:100%%;height:calc(100%% - %dpx);border:0}</style>
<iframe class="lesen" src="%s"></iframe>
<script>window.__m=[];addEventListener('message',e=>window.__m.push(e.data));function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
# Beobachter im Leser: Rollbewegungen, Höhe des Dokuments, Größen (ResizeObserver auf dem Leser und main)
BEOB = r"""() => { const de = document.documentElement, w = document.querySelector('.nbrw.l-app'), m = w.querySelector('.l-lesen');
  const B = window.__beob = {roll: 0, hoehe: 0, ro: 0, sh: de.scrollHeight, y: scrollY};
  addEventListener('scroll', () => { if (Math.abs(scrollY - B.y) > 0.01) { B.roll++; B.y = scrollY } }, {passive: true});
  const ro = new ResizeObserver(() => { B.ro++; if (de.scrollHeight !== B.sh) { B.hoehe++; B.sh = de.scrollHeight } }); ro.observe(w); ro.observe(m);
  B.start = () => { B.roll = 0; B.hoehe = 0; B.ro = 0; B.sh = de.scrollHeight; B.y = scrollY; B.ro0 = true }; return true }"""
ANKER = r"""() => { const s = document.querySelector('.l-seite:not([hidden])'); const k = [...s.querySelectorAll('p, dt, dd, h2, .l-abb, .l-karte')]
  .filter(e => { const r = e.getBoundingClientRect(); return r.height > 0 && r.top >= 0 && r.bottom <= innerHeight }); const e = k[0];
  return e ? {t: e.getBoundingClientRect().top, y: scrollY, max: document.documentElement.scrollHeight - document.documentElement.clientHeight} : null }"""
def main():
    # ---------------------------------------------------------------- R4, R5: Quellen (ohne Browser)
    src = open(os.path.join(ROOT, "notebooks", "sets", "chapters", "c01.py"), encoding="utf-8").read()
    tree = ast.parse(src); de = en = None
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "concept_box" and len(n.args) > 1:
            a = n.args[1]
            if isinstance(a, ast.List):      # n2 (27.12.2026): two formulas, each on its own line
                en, de = (" ".join(ast.literal_eval(x.args[k]) for x in a.elts) for k in (0, 1)); continue
            if isinstance(a, ast.Call) and getattr(a.func, "id", "") == "_nbL": en, de = ast.literal_eval(a.args[0]), ast.literal_eval(a.args[1])
            elif isinstance(a, ast.Constant): en = de = a.value
    ok4 = bool(de) and "Elemente von" in de and "oder" in de and "elements" not in de and "the elements of" in (en or "")
    gut = None
    if ok4:
        try:
            import matplotlib; matplotlib.use("Agg"); from matplotlib.mathtext import math_to_image; import io
            math_to_image(de, io.BytesIO(), format="svg"); gut = True
        except Exception as e: gut = str(e)[:80]
    row("R4", ok4 and gut is True, {"de": de, "en": en, "Formel setzbar": gut})
    sys.path.insert(0, os.path.join(ROOT, "toolkit"))
    try:
        import importlib, katalog; importlib.reload(katalog)
        q = katalog.quelle(os.path.join(ROOT, "notebooks", "vorlage", "chapters", "_setup.py"))
    except Exception as e: q = {"fehler": str(e)[:80]}
    tpl = open(os.path.join(ROOT, "toolkit", "chapter_template.py"), encoding="utf-8").read()
    pk = open(os.path.join(ROOT, "toolkit", "paket.py"), encoding="utf-8").read()
    bv = open(os.path.join(ROOT, "toolkit", "build", "notebook.py"), encoding="utf-8").read()
    setup = open(os.path.join(ROOT, "notebooks", "vorlage", "chapters", "_setup.py"), encoding="utf-8").read()
    try:
        import paket; importlib.reload(paket)
        mt = paket.meta({"id": "vorlage", "nb_version": "1", "toolkit": "t", "seed": {}, "mode": "both", "title": "Notebook title",
                         "meta": {"title": "Notebook title", "katalog_titel": "Template for your own notebooks", "katalog_titel_de": "Vorlage für eigene Notebooks"}},
                        {"title_de": "Titel des Notebooks"}, {}, "h")
        mtitel, moer = mt["title"], mt["oer"].get("title")
    except Exception as e: mtitel, moer = str(e)[:80], None
    ok5 = (isinstance(q, dict) and q.get("titel") == "Template for your own notebooks" and q.get("katalog_titel_de") == "Vorlage für eigene Notebooks"
           and '"katalog_titel": ""' in tpl and 'set_notebook("vorlage", "Notebook title")' in setup and 'katalog_titel=entry["katalog_titel"]' in bv
           and mtitel == {"en": "Template for your own notebooks", "de": "Vorlage für eigene Notebooks"} and moer == "Notebook title")
    row("R5", ok5, {"Katalog (katalog.py)": isinstance(q, dict) and q.get("titel"), "meta.json title": mtitel, "Deckblatt (oer.title)": moer})

    # ---------------------------------------------------------------- Browser
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); base = "http://127.0.0.1:%d" % srv.server_address[1]
    def url(nb):
        v = json.load(open(os.path.join(DIST, "inhalt", nb, "aktuell.json")))["v"]
        return "%s/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (base, tv, nb, v)
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
        def oeffnen(nb, w, h, handy=False, app=True, dsf=1, kopf=68, init=""):
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE", color_scheme="dark", is_mobile=handy, has_touch=handy, device_scale_factor=dsf)
            if init: ctx.add_init_script(init)
            u0 = url(nb); k = 0 if handy else kopf
            def gate(route):
                u = route.request.url
                if u.startswith(base + "/_app.html"): return route.fulfill(status=200, content_type="text/html", body=APP % (k, k, u0))
                if u.startswith(base + "/") or u.startswith(("data:", "blob:")): return route.continue_()
                return route.abort()
            ctx.route("**/*", gate)
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(str(e)[:160]))
            if app: pg.goto(base + "/_app.html")
            else: pg.goto(u0)
            f = None
            for _ in range(120):
                f = (next((x for x in pg.frames if "lesen.html" in x.url and x != pg.main_frame), None) if app else pg.main_frame)
                if f and f.evaluate("() => !!document.querySelector('.l-app[data-bereit]')"): break
                pg.wait_for_timeout(250)
            if app:
                pg.evaluate("() => an({digiKopfApp: true, unten: false, zurueck: 'schreibtisch'})")
                pg.evaluate("() => an({digiLernen: {rechnen: false, code: false}})")
            pg.wait_for_timeout(700); return ctx, pg, f
        def geh(pg, f, s): f.evaluate("s => __nbReader.geh(s)", s); pg.wait_for_timeout(600)
        def ueber(f): return f.evaluate("() => { const h = document.querySelector('.l-halter'), hh = h ? h.getBoundingClientRect().height : 0; return Math.round(document.documentElement.scrollHeight - hh - document.documentElement.clientHeight) }")
        def dicht(f): return f.evaluate("() => document.querySelector('.nbrw.l-app').getAttribute('data-l-dicht') || ''")
        def rahmen(pg, dh): pg.evaluate("d => { const i = document.querySelector('iframe'); i.style.height = 'calc(100% - ' + (parseFloat(getComputedStyle(i).top) || 0) + 'px + ' + d + 'px)' }", dh)
        def zumEnde(pg, f, handy):
            if handy:
                c = pg.context.new_cdp_session(pg)
                for _ in range(14):
                    for typ, y in (("touchStart", 700), ("touchMove", 500), ("touchMove", 250), ("touchEnd", None)):
                        c.send("Input.dispatchTouchEvent", {"type": typ, "touchPoints": [] if y is None else [{"x": 200, "y": y}]}); pg.wait_for_timeout(16)
                    pg.wait_for_timeout(60)
                f.evaluate("() => scrollTo(0, 1e7)")
            else:
                pg.mouse.move(700, 500)
                for _ in range(40): pg.mouse.wheel(0, 400); pg.wait_for_timeout(25)
                for _ in range(4): pg.mouse.wheel(0, 300); pg.wait_for_timeout(80)
            pg.wait_for_timeout(1000)
        def ruhe(pg, f, ms=3000):
            n0 = len(pg.evaluate("() => window.__m")); f.evaluate("() => __beob.start()"); pg.wait_for_timeout(ms)
            B = f.evaluate("() => ({roll: __beob.roll, hoehe: __beob.hoehe})"); m = pg.evaluate("() => window.__m").__len__() - n0
            return [B["roll"], B["hoehe"], m]

        # ---------------------------------------------------------------- R2
        ctx, pg, f = oeffnen("vorlage", 1920, 1080)
        geh(pg, f, "quellen"); u1, d1 = ueber(f), dicht(f)
        for i in range(12): rahmen(pg, 0.4 if i % 2 else -0.4); pg.wait_for_timeout(60)
        rahmen(pg, 0); pg.wait_for_timeout(700); d1b = dicht(f); f.evaluate(BEOB); r1 = ruhe(pg, f, 2000)
        ctx.close()
        ctx, pg, f = oeffnen("complex-numbers", 1920, 1080); geh(pg, f, "k2"); u2, d2 = ueber(f), dicht(f); ctx.close()
        breit = {}
        for nb, s in (("sets", "k1"), ("complex-numbers", "k4")):
            ctx, pg, f = oeffnen(nb, 390, 844, handy=True); geh(pg, f, s)
            breit[nb + "/" + s] = f.evaluate("""() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-formel')].filter(e => e.offsetParent)
              .map(e => { const s = e.querySelector('svg') || e; return Math.round(s.getBoundingClientRect().right - document.documentElement.clientWidth) }).filter(x => x > 1).length""")
            ctx.close()
        row("R2", u1 <= 0 and d1 in ("1", "2") and d1b == d1 and r1 == [0, 0, 0] and u2 > 240 and d2 == "" and not any(breit.values()),
            {"Vorlage Quellen: über / Stufe": [u1, d1], "nach Zappeln": d1b, "Ruhe [Rollen, Höhe, Nachr.]": r1, "Complex k2 über / Stufe": [u2, d2], "Formeln über dem Rand": breit})

        # ---------------------------------------------------------------- R3
        alt = "try{localStorage.setItem('digi.lesen.schrift','4')}catch(e){}"
        ctx, pg, f = oeffnen("complex-numbers", 1366, 768, app=False, init=alt)
        aa_pc = f.evaluate("() => [...document.querySelectorAll('.l-aa-z, .l-aa')].filter(e => e.offsetParent).length")
        schrift = f.evaluate("() => document.querySelector('.nbrw.l-app').getAttribute('data-schrift')")
        einst = f.evaluate("() => { const b = document.querySelector('.l-kopf .l-einst'); if (!b || !b.offsetParent) return null; b.click(); return true }"); pg.wait_for_timeout(400)
        blatt = f.evaluate("() => { const d = document.querySelector('.l-blatt-aa'); if (!d) return null; return {schrift: [...d.querySelectorAll('.l-groesse')].filter(e => e.offsetParent).length, aa: /\\bAa\\b/.test(d.innerText), zeilen: d.querySelectorAll('.l-zeile').length} }")
        ctx.close()
        ctx, pg, f = oeffnen("complex-numbers", 390, 844, handy=True, app=False)
        unten = f.evaluate("() => [...document.querySelectorAll('.l-unten .l-ub')].map(b => b.innerText.trim().replace(/\\s+/g, ' '))"); ctx.close()
        ctx, pg, f = oeffnen("complex-numbers", 1366, 768, app=True)
        in_app = f.evaluate("() => [...document.querySelectorAll('.l-einst, .l-aa-z, .l-ub[data-was=aa]')].length"); ctx.close()
        row("R3", aa_pc == 0 and schrift in (None, "2") and einst and blatt and blatt["schrift"] == 0 and not blatt["aa"] and not any("Aa" in x for x in unten) and in_app == 0,
            {"Aa am PC": aa_pc, "data-schrift (gemerkt 4)": schrift, "Einstellungen ohne App": blatt, "Handy unten": unten, "in der App (Knöpfe)": in_app})

        # ---------------------------------------------------------------- R6
        a = {}
        for name, nb, s, w, h, handy, dsf in (("PC Quellen", "complex-numbers", "quellen", 1366, 768, False, 1),
                                              ("PC Abbildungen", "complex-numbers", "k2", 1920, 1080, False, 1),
                                              ("PC Zoom 80 %", "complex-numbers", "quellen", 1600, 1000, False, 0.8),
                                              ("Handy Quellen", "complex-numbers", "quellen", 390, 844, True, 3),
                                              ("Handy Zoom", "sets", "quellen", 412, 869, True, 2.625)):
            ctx, pg, f = oeffnen(nb, w, h, handy=handy, dsf=dsf); geh(pg, f, s); f.evaluate(BEOB); zumEnde(pg, f, handy)
            a[name] = ruhe(pg, f)
            if name == "PC Quellen" or name == "Handy Quellen":
                # b: das Fenster wird 56 px höher (Handy-Leiste weg) und wieder kleiner
                t0 = f.evaluate(ANKER); rahmen(pg, 56); pg.wait_for_timeout(700); t1 = f.evaluate(ANKER); rahmen(pg, 0); pg.wait_for_timeout(700); t2 = f.evaluate(ANKER)
                a[name + " b"] = [round(abs(t1["t"] - t0["t"])), round(abs(t2["t"] - t0["t"]))]
                # c: die Seite wird kurz 200 px kürzer (oben), dann wieder lang
                t0 = f.evaluate(ANKER)
                f.evaluate("() => { const s = document.querySelector('.l-seite:not([hidden])'); const x = document.createElement('div'); x.id = 'r12x'; x.style.height = '200px'; s.prepend(x) }"); pg.wait_for_timeout(300)
                f.evaluate("() => { scrollTo(0, 1e7) }"); pg.wait_for_timeout(500); t0 = f.evaluate(ANKER)
                f.evaluate("() => { document.getElementById('r12x').style.display = 'none' }"); pg.wait_for_timeout(300)
                f.evaluate("() => { document.getElementById('r12x').style.display = '' }"); pg.wait_for_timeout(700); t2 = f.evaluate(ANKER)
                a[name + " c"] = round(abs(t2["t"] - t0["t"]))
                # d: der Rahmen zappelt um ±0,4 px
                t0 = f.evaluate(ANKER)
                for i in range(20): rahmen(pg, 0.4 if i % 2 else -0.4); pg.wait_for_timeout(50)
                rahmen(pg, 0); pg.wait_for_timeout(1000); t2 = f.evaluate(ANKER)
                vh = f.evaluate("() => document.querySelector('.nbrw.l-app').style.getPropertyValue('--l-vh')")
                a[name + " d"] = [round(abs(t2["t"] - t0["t"]), 1), vh, ruhe(pg, f)]
            ctx.close()
        ok6a = all(a[k] == [0, 0, 0] for k in ("PC Quellen", "PC Abbildungen", "PC Zoom 80 %", "Handy Quellen", "Handy Zoom"))
        ok6b = all(a[k + " b"] == [0, 0] for k in ("PC Quellen", "Handy Quellen"))
        ok6c = all(a[k + " c"] == 0 for k in ("PC Quellen", "Handy Quellen"))
        ok6d = all(a[k + " d"][0] <= 1 and re.match(r"^\d+px$", a[k + " d"][1] or "") and a[k + " d"][2] == [0, 0, 0] for k in ("PC Quellen", "Handy Quellen"))
        row("R6", ok6a and ok6b and ok6c and ok6d, {"a Ruhe [Rollen, Höhe, Nachr.]": {k: v for k, v in a.items() if not k[-2:] in (" b", " c", " d")},
            "b Leiste +56 px (Text bewegt: höher, zurück)": {k: a[k + " b"] for k in ("PC Quellen", "Handy Quellen")},
            "c kurz kürzer (Text danach)": {k: a[k + " c"] for k in ("PC Quellen", "Handy Quellen")},
            "d ±0,4 px [Text, --l-vh, Ruhe]": {k: a[k + " d"] for k in ("PC Quellen", "Handy Quellen")}})
        b.close()
    row("R7", not fehler, {"Seitenfehler": fehler[:3]})
    print("LESER R12 OK" if not fails else "LESER R12 RED: " + ", ".join(fails)); return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(main())
