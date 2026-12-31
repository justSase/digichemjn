"""Runde 9 (10.12.2026, Werkstatt N; Sase 22:55) — stufe4-leser. Ein Test je Punkt; der Leser aus dist/ in einer kleinen Ersatz-App
(gleiche Herkunft, nur im Test, mit {digiKopfApp} wie in der App 3x):
    python3 tests/regress/leser_r9.py [--dist dist] [--nb vorlage] [--root .]
  S1 keine Notiz zum Kapitel mehr (kein Feld, keine Beschriftung am Kapitelende); die Notizen an Stellen (Randspalte) bleiben
  S2 „Quellen und Lizenz“ ist ein Kasten (Feld | Angabe) mit Titel, Autor:innen, Einrichtung, Lizenz, Version, DOI, Repositorium;
     keine losen Feldzeilen mehr; kein Platzhalter („… eintragen …“) sichtbar, leere Angaben stehen grau als „noch offen“
  S3 keine Meta-Zeile unter den Kapiteltiteln und kein Erklärsatz unter den Titeln von Einführung, Fazit, Quellen
  S4 Breite je Bildschirm (1366, 1920, 2560): Abbildung, Formel, Merksatz, Begriffe, Tabelle, Übung, Code, Kopf und Kapitelende links
     und rechts bündig und breit (≥ 760 / 1100 / 1400 px); der Fließtext bleibt innerhalb dieser Breite (Runde 10: mittig, leser_r10 T1)
     und hat höchstens 90 Zeichen je Zeile; die Quellen-Spalte ist schmal (≤ 230 / 290 / 350 px)
  S5 „Hier beginnen“ heißt in den Quellen „Einführung in digi Notebooks“ (de.txt, card_facts.py, build_*.py); englisch seit Runde 10
     „Introduction to digi Notebooks“
  S6 keine Seitenfehler (Schutz)
  S7 (Nachtrag Sase 23:16; Runde 10: die Vorlage behält Platzhalter) Autor in den fünf Fach-Notebooks „Samuel Wiese“; im Leser eines
     Fach-Notebooks steht er bei Autor:innen, und „Zitieren als“ hat das übliche Format: Wiese, S. (Jahr). Titel. digiChemJN,
     Einrichtung. Version x. CC BY-SA 4.0. DOI folgt. (Mit --nb vorlage prüft S7 nur die Quellen; die Vorlage prüft leser_r10 T6.)
exit 0 = LESER R9 OK."""
import sys, os, json, glob, re, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(A[A.index("--root") + 1]) if "--root" in A else os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
NB = A[A.index("--nb") + 1] if "--nb" in A else "vorlage"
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
<style>html,body{margin:0;height:100%%}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style><iframe class="lesen" src="%s"></iframe>
<script>function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
BREIT = {"abbildung": ".l-abb", "formel": ":is(.l-text,.l-tor,.l-teil) > .l-formel", "merksatz": ".l-merk", "begriffe": ".l-begriffe",
         "tabelle": ".l-tab-box", "uebung": ".l-karte", "kopf": ".l-kap-kopf", "kapitelende": ".l-ende", "steckbrief": ".l-steckbrief"}
FLIESS = {"absatz": ":is(.l-text,.l-tor,.l-teil) > p.l-lt", "liste": ":is(.l-text,.l-tor,.l-teil) > :is(ul,ol)"}
GEO = r"""([breit, fliess]) => { const s = [...document.querySelectorAll('.l-seite')].find(x => x.offsetParent); if (!s) return null;
  const sicht = e => e.offsetParent !== null && e.getBoundingClientRect().width > 2;
  const kanten = q => { const o = {}; for (const [k, sel] of Object.entries(q)) { const r = [...s.querySelectorAll(sel)].filter(sicht).map(e => e.getBoundingClientRect());
    if (r.length) o[k] = [Math.round(Math.min(...r.map(x => x.left))), Math.round(Math.max(...r.map(x => x.left))), Math.round(Math.min(...r.map(x => x.right))), Math.round(Math.max(...r.map(x => x.right)))]; } return o; };
  const zeichen = [...s.querySelectorAll(':is(.l-text,.l-tor,.l-teil) > p.l-lt')].filter(sicht).map(p => { const lh = parseFloat(getComputedStyle(p).lineHeight) || 30;
    const n = Math.round(p.getBoundingClientRect().height / lh); return n >= 3 ? Math.round((p.innerText || '').length / n) : 0 }).filter(Boolean);
  const rand = [...s.querySelectorAll(':is(.l-text,.l-tor) > .l-rand')].filter(sicht).map(e => e.getBoundingClientRect());   // die Spalte selbst
  return {seite: __nbReader.seite(), breit: kanten(breit), fliess: kanten(fliess), zeichen: zeichen.length ? Math.max(...zeichen) : 0,
          rand: rand.length ? Math.round(Math.max(...rand.map(x => x.right)) - Math.min(...rand.map(x => x.left))) : 0} }"""
def quelltext():
    bad, good = [], []
    for f in ["notebooks/start-here/chapters/de.txt", "toolkit/card_facts.py", "toolkit/build/notebook.py"]:
        p = f if os.path.isabs(f) else os.path.join(ROOT, f)
        if not os.path.exists(p): continue
        t = open(p, encoding="utf-8").read()
        if "Hier beginnen" in t: bad.append(os.path.relpath(p, ROOT))
        if "Einführung in digi Notebooks" in t: good.append(os.path.relpath(p, ROOT))
    de = open(os.path.join(ROOT, "notebooks/start-here/chapters/de.txt"), encoding="utf-8").read()
    return bad, good, bool(re.search(r"en: (Start here|Introduction to digi Notebooks)\nde: Einführung in digi Notebooks\n", de))
def main():
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); base = "http://127.0.0.1:%d" % srv.server_address[1]
    lesen = "%s/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (base, tv, NB, v)
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
        def gate(route):
            u = route.request.url
            if u.startswith(base + "/_app.html"): return route.fulfill(status=200, content_type="text/html", body=APP % lesen)
            if u.startswith(base + "/") or u.startswith(("data:", "blob:")): return route.continue_()
            return route.abort()
        def oeffnen(w, h, lernen=None):
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE", color_scheme="dark"); ctx.route("**/*", gate)
            pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:160])); pg.goto(base + "/_app.html"); f = None
            for _ in range(120):
                f = next((x for x in pg.frames if "lesen.html" in x.url), None)
                if f and f.evaluate("() => !!document.querySelector('.l-app[data-bereit]')"): break
                pg.wait_for_timeout(250)
            pg.evaluate("() => an({digiKopfApp: true})")
            if lernen: pg.evaluate("m => an(m)", {"digiLernen": lernen})
            pg.wait_for_timeout(900); return ctx, pg, f
        ctx, pg, f = oeffnen(1366, 768)
        # S1
        f.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(300)
        s1 = f.evaluate("""() => ({feld: document.querySelectorAll('.l-notizfeld, textarea[id*="-notiz-"]').length,
            text: /Deine Notiz zu Kapitel|Your note on chapter/.test(document.querySelector('.nbrw.l-app').innerText), stellen: !!window.__nbRand})""")
        row("S1", s1["feld"] == 0 and not s1["text"] and s1["stellen"], s1)
        # S2
        f.evaluate("() => __nbReader.geh('quellen')"); pg.wait_for_timeout(400)
        s2 = f.evaluate(r"""() => { const q = document.querySelector('.l-seite[data-seite=quellen]'); const sb = q && q.querySelector('.l-steckbrief');
            const lg = document.querySelector('.nbrw.l-app').getAttribute('data-nbrw-lang') || 'de';
            const t = e => { const c = e.cloneNode(true); c.querySelectorAll('[data-nbrw-l]').forEach(x => { if (x.getAttribute('data-nbrw-l') !== lg) x.remove() }); return c.textContent.replace(/\s+/g, ' ').trim() };
            const dts = sb ? [...sb.querySelectorAll('dt')].map(t) : [];
            const lose = q ? [...q.querySelectorAll('.l-teil > p.l-lt, .l-text > p.l-lt')].map(t).filter(x => /^(Titel|Autor:innen|Einrichtung|Lizenz|Version|DOI|Repositorium)$/.test(x)).length : -1;
            const offen = sb ? [...sb.querySelectorAll('dd.l-offen')].map(e => e.innerText.trim()) : [];
            const feld = n => { const d = sb && [...sb.querySelectorAll('dt')].find(x => t(x) === n); return d ? t(d.nextElementSibling) : null };
            return {autor: feld('Autor:innen'), zitat: feld('Zitieren als'), dts, lose, offen, platzhalter: q ? /eintragen|enter the authors|placeholder/i.test(q.innerText) : true} }""")
        need = ["Titel", "Autor:innen", "Einrichtung", "Lizenz", "Version", "DOI", "Repositorium"]
        row("S2", all(x in s2["dts"] for x in need) and s2["lose"] == 0 and not s2["platzhalter"] and s2["offen"] and all(x == "noch offen" for x in s2["offen"]),
            {"fehlt": [x for x in need if x not in s2["dts"]], "lose": s2["lose"], "platzhalter": s2["platzhalter"], "offen": len(s2["offen"])})
        s7 = {"autor": s2.get("autor"), "zitat": s2.get("zitat")}
        ctx.close()
        # S3 und S4: alle Kapitel offen (nur lesen) und normal (Übungen), je Breite
        s3, s4, det4 = [], True, {}
        for w, h, mind, rmax in ((1366, 768, 760, 230), (1920, 1080, 1100, 290), (2560, 1440, 1400, 350)):
            d = {"links": 0, "rechts_breit": 0, "fliess_ueber": 0, "breite": 99999, "zeichen": 0, "rand": 0, "seiten": 0}
            for lernen in ({"rechnen": False, "code": False}, None):
                ctx, pg, f = oeffnen(w, h, lernen)
                ids = ["einf"] + ["k%d" % i for i in range(1, 15)] + ["fazit", "quellen"] if lernen else ["k1"]
                for sid in ids:
                    f.evaluate("s => __nbReader.geh(s)", sid); pg.wait_for_timeout(250)
                    if f.evaluate("() => __nbReader.seite()") != sid: continue
                    if w == 1366 and lernen: s3.append([sid, f.evaluate("() => [...document.querySelectorAll('.l-seite:not([hidden]) :is(.l-kap-meta, .l-meta-satz)')].filter(e => e.offsetParent).length")])
                    g = f.evaluate(GEO, [BREIT, FLIESS]); d["seiten"] += 1
                    alle = list(g["breit"].values()) + list(g["fliess"].values())
                    if not alle: continue
                    L = [x for k in (list(g["breit"].values()) or alle) for x in k[:2]]; d["links"] = max(d["links"], max(L) - min(L))
                    if g["breit"]:
                        R = [x for k in g["breit"].values() for x in k[2:]]; d["rechts_breit"] = max(d["rechts_breit"], max(R) - min(R))
                        d["breite"] = min(d["breite"], max(R) - min(L))
                        if g["fliess"]: d["fliess_ueber"] = max(d["fliess_ueber"], max(x[3] for x in g["fliess"].values()) - max(R), min(L) - min(x[0] for x in g["fliess"].values()))
                    d["zeichen"] = max(d["zeichen"], g["zeichen"]); d["rand"] = max(d["rand"], g["rand"])
                ctx.close()
            ok = d["links"] <= 1 and d["rechts_breit"] <= 1 and d["fliess_ueber"] <= 1 and d["breite"] >= mind and d["zeichen"] <= 90 and d["rand"] <= rmax
            det4[w] = d; s4 = s4 and ok
        row("S3", all(n == 0 for _, n in s3) and len(s3) > 3, [x for x in s3 if x[1]] or "%d Seiten ohne Meta-Zeile" % len(s3))
        row("S4", s4, det4)
        b.close()
    bad, good, de_ok = quelltext()
    row("S5", not bad and de_ok and len(good) >= 3, {"noch alt": bad, "neu": len(good), "de.txt": de_ok})
    row("S6", not fehler, fehler[:3])
    quellen = [q for q in sorted(glob.glob(os.path.join(ROOT, "notebooks", "*", "chapters", "_setup*.py"))) if not q.replace(os.sep, "/").endswith("vorlage/chapters/_setup.py")]
    ohne = [os.path.relpath(q, ROOT) for q in quellen if 'authors=["Samuel Wiese"]' not in open(q, encoding="utf-8").read()]
    zit = re.fullmatch(r"Wiese, S\. \(20\d\d\)\. .+\. digiChemJN, .+\. Version \d+\.\d+\. CC BY-SA 4\.0\. DOI folgt\.", s7["zitat"] or "")
    leser = NB == "vorlage" or (s7["autor"] == "Samuel Wiese" and bool(zit))
    row("S7", len(quellen) == 5 and not ohne and leser, {"quellen": len(quellen), "ohne Autor": ohne, **s7})
    if fails: print("FAILURES: " + ", ".join(fails)); sys.exit(1)
    print("LESER R9 OK")
if __name__ == "__main__":
    main()
