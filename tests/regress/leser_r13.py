"""Stufe 7 (13.12.2026, Werkstatt N) — stufe7-leser. Ein Prüfpunkt je Punkt. Der Leser aus dist/ allein (lesen.html) und in einer kleinen
Ersatz-App (gleiche Herkunft, nur im Test):
    python3 tests/regress/leser_r13.py [--dist dist]
  E1  Englisch vollständig: (a) die Wörterbücher des Lesers (reader/02-words.js WT, reader/18-margin.js T, reader/00-selection.js BAUSTEINE) haben jeden
      Schlüssel in beiden Sprachen; (b) auf Englisch steht nirgends sichtbarer deutscher Text — Seiten, Inhalt (Panel am Handy),
      Suche (mit und ohne Treffer), Einstellungen, Fortschritts-Code, falsche Antwort, Hinweise, Überspringen, Lösung, Notiz,
      Quellen-Kasten, Protokoll (localStorage digi.lesen.protokoll = 1); allein und in der App, 1366 und Handy. Eigennamen
      (Fakultät, Universität, Lehrveranstaltung) sind erlaubt
  E2  Schriftgröße ganz weg: {digiLernen:{schrift:4}} der App ändert nichts (kein data-schrift, gleiche Leseschrift); gemerkte Werte
      (digi.lesen.schrift, schrift in <id>.app.lernen) werden verworfen; keine Wörter und keine Schnittstelle dafür; die Einführung
      nennt kein „Aa“ mehr
  E3  „Inhalt“ von der App gibt es nicht mehr: {digiLeserOeffne:'inhalt'} tut nichts (PC: Verzeichnis bleibt, Handy: kein Panel, kein
      Blatt); kein Code dafür (.l-ohne-inhalt); der Griff öffnet das Panel (Schutz)
  E4  Namen: nirgends „digi App“, „digi-App“, „digiStudies“, „Zentrale“, „in der App“, „the app“, „digi-Konto“; die Einstellungen
      sagen „digiChemJN Webseite“ / „digiChemJN Website“
  E5  keine Seitenfehler
exit 0 = LESER R13 OK."""
import sys, os, json, glob, re, threading, functools, http.server, socketserver, subprocess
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
<style>html,body{margin:0;height:100%%;overflow:hidden}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style><iframe class="lesen" src="%s"></iframe>
<script>window.__m=[];addEventListener('message',e=>window.__m.push(e.data));function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
# Deutsch auf der englischen Seite: Umlaute/ß oder häufige deutsche Wörter; Eigennamen erlaubt
SCAN = r"""(mode) => { const DE = /[äöüÄÖÜß]|\b(und|der|das|den|dem|nicht|noch|ist|mit|für|zum|zur|eine|einen|du|dein|deine|dich|dir|Kapitel|Übung|Aufgabe|Aufgaben|offen|gelöst|Seite|Inhalt|Suchen|Schreibtisch|Einstellungen|Quellen|Lizenz|weiter|zurück|schließen|öffnen|Notiz|Notizen|Lösung|Hinweis|Fortschritt|Titel|Rollen|Höhe|Fenster|Halter|gehalten|dicht|rollt)\b/;
 const NAME = /digi[ -]?App\b|digiStudies|Zentrale|in der App|\bthe app\b|digi app|digi-Konto|digi account/i;
 const ERLAUBT = /Albert-Ludwigs-Universität|Fakultät für Chemie und Pharmazie|Vertiefende Methoden|Günther|Sjöberg et al|Universität Freiburg|Univ\. Freiburg/;
 const re = mode === 'name' ? NAME : DE;
 const out = new Set(); const sicht = e => { if (!e) return false; if (!e.getClientRects().length) return false; const c = getComputedStyle(e); return c.visibility !== 'hidden' && c.opacity !== '0' };
 const w = document.createTreeWalker(document.body, 4); let n;
 while ((n = w.nextNode())) { const t = n.textContent.trim(); const p = n.parentElement; if (!t || !p || p.closest('script,style,svg,code,pre,textarea')) continue;
   if (!p.closest('.l-sr') && !sicht(p)) continue; if (re.test(t) && !ERLAUBT.test(t)) out.add((p.className || p.tagName).toString().slice(0, 24) + ' | ' + t.slice(0, 90)); }
 document.querySelectorAll('[aria-label],[title],[placeholder]').forEach(e => { if (e.closest('svg') || !sicht(e)) return; ['aria-label', 'title', 'placeholder'].forEach(a => { const v = e.getAttribute(a); if (v && re.test(v) && !ERLAUBT.test(v)) out.add(a + ' ' + (e.className || e.tagName).toString().slice(0, 24) + ' | ' + v.slice(0, 90)) }) });
 return [...out] }"""
def woerterbuecher():
    """→ {datei: [Probleme]} (Schlüssel nur in einer Sprache, leere englische Werte, ungleiche Listenlänge)"""
    js = r"""const fs = require('fs'), P = process.argv[1], out = {};
const obj = (s, start) => { let i = s.indexOf('{', start), d = 0, a = i, q = null; for (; i < s.length; i++) { const c = s[i];
  if (q) { if (c === '\\') { i++; continue } if (c === q) q = null; continue } if (c === "'" || c === '"' || c === '`') { q = c; continue }
  if (c === '{') d++; else if (c === '}') { d--; if (!d) break } } return eval('(' + s.slice(a, i + 1) + ')') };
const vgl = (name, de, en) => { const p = [];
  for (const k in de) { if (!(k in en)) p.push(name + '.' + k + ': kein en'); else if (en[k] === '' || en[k] == null) p.push(name + '.' + k + ': en leer');
    else if (Array.isArray(de[k]) && (!Array.isArray(en[k]) || en[k].length !== de[k].length)) p.push(name + '.' + k + ': Liste ungleich');
    else if (de[k] && typeof de[k] === 'object' && !Array.isArray(de[k])) p.push(...vgl(name + '.' + k, de[k], en[k] || {})) }
  for (const k in en) if (!(k in de)) p.push(name + '.' + k + ': kein de'); return p };
let s = fs.readFileSync(P + '/02-words.js', 'utf8'); const WT = obj(s, s.indexOf('var WORDS = {')); out['02-words.js'] = vgl('WORDS', WT.de, WT.en);
s = fs.readFileSync(P + '/18-margin.js', 'utf8'); const T = obj(s, s.indexOf('var T = {')); out['18-margin.js'] = vgl('T', T.de, T.en);
s = fs.readFileSync(P + '/00-selection.js', 'utf8'); const B = obj(s, s.indexOf('var ELEMENTS = {')); out['00-selection.js'] = [];
for (const k in B) { if (!B[k].en) out['00-selection.js'].push(k + ': kein en'); if (B[k].aus && !B[k].aus.en) out['00-selection.js'].push(k + '.aus: kein en') }
out.texte = Object.entries(WT.de).concat(Object.entries(WT.en)).map(([k, v]) => [k, JSON.stringify(v)]);
console.log(JSON.stringify(out));"""
    r = subprocess.run(["node", "-e", js, os.path.join(ROOT, "toolkit", "reader", "js", "reader")], capture_output=True, text=True)
    if r.returncode: return {"fehler": [r.stderr[-300:]]}, []
    d = json.loads(r.stdout); return {k: v for k, v in d.items() if k != "texte"}, d["texte"]

def main():
    wb, texte = woerterbuecher()
    js = "".join(open(p, encoding="utf-8").read() for p in sorted(glob.glob(os.path.join(ROOT, "toolkit", "reader", "js", "reader", "*.js"))))
    css = "".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(ROOT, "toolkit", "css", "*.css")))
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); base = "http://127.0.0.1:%d" % srv.server_address[1]
    def url(nb, lang):
        v = json.load(open(os.path.join(DIST, "inhalt", nb, "aktuell.json")))["v"]
        return "%s/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (base, tv, nb, v, lang)
    from playwright.sync_api import sync_playwright
    fehler = []; funde = {}; namen = {}
    with sync_playwright() as P:
        b = P.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
        def oeffnen(nb, w, h, lang="en", app=False, init=""):
            handy = w < 500
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="en-US" if lang == "en" else "de-DE", color_scheme="dark", is_mobile=handy, has_touch=handy)
            ctx.add_init_script("try{localStorage.setItem('digi.lesen.protokoll','1')}catch(e){}" + init)
            u0 = url(nb, lang)
            def gate(route):
                u = route.request.url
                if u.startswith(base + "/_app.html"): return route.fulfill(status=200, content_type="text/html", body=APP % u0)
                if u.startswith(base + "/") or u.startswith(("data:", "blob:")): return route.continue_()
                return route.abort()
            ctx.route("**/*", gate)
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(str(e)[:160]))
            pg.goto(base + "/_app.html" if app else u0); f = None
            for _ in range(120):
                f = next((x for x in pg.frames if "lesen.html" in x.url and (x != pg.main_frame or not app)), None)
                if f and f.evaluate("() => !!document.querySelector('.l-app[data-bereit]')"): break
                pg.wait_for_timeout(250)
            if app:
                pg.evaluate("() => an({digiKopfApp: true, unten: false, zurueck: 'schreibtisch'})")
                pg.evaluate("l => an({digiLernen: {rechnen: true, code: true, sprache: l, vorschlag: true}})", lang)
            pg.wait_for_timeout(600); return ctx, pg, f
        def scan(f, tag, mode, ziel):
            for x in f.evaluate(SCAN, mode): ziel.setdefault(tag, []).append(x)
        def klick(f, sel): f.evaluate("s => { const b = document.querySelector('.l-seite:not([hidden]) ' + s) || document.querySelector(s); if (b) { b.hidden = false; b.click() } }", sel)
        # ---------------------------------------------------------------- E1 + E4: Englisch (und Namen) über viele Zustände
        for lang in ("en", "de"):
            for app in (False, True):
                for w, h in ((1366, 768), (390, 844)):
                    ziel = funde if lang == "en" else {}
                    ctx, pg, f = oeffnen("complex-numbers", w, h, lang, app); tag = "%s %s %d" % (lang, "App" if app else "allein", w)
                    def beide(t):
                        if lang == "en": scan(f, tag + " " + t, "de", funde)
                        scan(f, tag + " " + t, "name", namen)
                    f.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(300); beide("k1")
                    f.evaluate("""() => { const s = document.querySelector('.l-seite:not([hidden])'); s.querySelectorAll('input.nbrw-input').forEach(i => { i.value = '999'; i.dispatchEvent(new Event('input', {bubbles: true})) }); const c = s.querySelector('.nbrw-check'); c && c.click() }""")
                    pg.wait_for_timeout(450); beide("falsch")
                    for _ in range(3): klick(f, ".nbrw-hintbtn"); pg.wait_for_timeout(200)
                    beide("Hinweise")
                    klick(f, ".nbrw-skipbtn"); pg.wait_for_timeout(350); beide("Überspringen")
                    klick(f, ".nbrw-solbtn"); pg.wait_for_timeout(350); beide("Lösung")
                    klick(f, ".l-notiz-knopf"); pg.wait_for_timeout(350); beide("Notiz"); pg.keyboard.press("Escape")
                    f.evaluate("() => __nbReader.oeffne('suche')"); pg.wait_for_timeout(300)
                    for q in ("zzzqqq", "complex"):
                        f.evaluate("q => { const i = document.querySelector('.l-blatt input'); if (i) { i.value = q; i.dispatchEvent(new Event('input', {bubbles: true})) } }", q); pg.wait_for_timeout(450); beide("Suche " + q)
                    f.evaluate("() => __nbReader.schliesse()")
                    if w < 500: klick(f, ".l-inhalt-griff"); pg.wait_for_timeout(400); beide("Panel"); pg.keyboard.press("Escape")
                    for sid in ("k2", "fazit", "quellen", "einf"):
                        f.evaluate("s => __nbReader.geh(s)", sid); pg.wait_for_timeout(250); f.evaluate("() => scrollTo(0, 1e7)"); pg.wait_for_timeout(250); beide(sid)
                    if not app:
                        f.evaluate("() => __nbReader.oeffne('aa')"); pg.wait_for_timeout(300); beide("Einstellungen")
                        f.evaluate("() => { const b = [...document.querySelectorAll('.l-blatt-aa button')].find(x => /progress code|Fortschrittscode/i.test(x.innerText)); b && b.click() }"); pg.wait_for_timeout(500); beide("Code")
                        f.evaluate("() => { const b = [...document.querySelectorAll('.l-blatt-aa button')].find(x => /start over|von vorn/i.test(x.innerText)); b && b.click() }"); pg.wait_for_timeout(300); beide("von vorn")
                    ctx.close()
        n1 = sum(len(v) for v in funde.values())
        wb_n = sum(len(v) for v in wb.values())
        row("E1", wb_n == 0 and n1 == 0, {"Wörterbücher (Lücken)": {k: v[:3] for k, v in wb.items() if v}, "deutsch auf Englisch": n1,
                                           "Beispiele": sorted({x for v in funde.values() for x in v})[:5]})
        # ---------------------------------------------------------------- E2 Schriftgröße
        alt = "try{localStorage.setItem('digi.lesen.schrift','4');localStorage.setItem('digichemjn.complex-numbers.reader.app.lernen',JSON.stringify({rechnen:true,code:true,genauigkeit:'standard',schrift:4}))}catch(e){}"
        ctx, pg, f = oeffnen("complex-numbers", 1366, 768, "de", True, init=alt)
        f.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(300)
        fs = "() => { const p = document.querySelector('.l-seite:not([hidden]) p.l-lt'); return [document.querySelector('.nbrw.l-app').getAttribute('data-schrift'), p ? getComputedStyle(p).fontSize : null] }"
        v0 = f.evaluate(fs); pg.evaluate("() => an({digiLernen: {schrift: 4}})"); pg.wait_for_timeout(500); v1 = f.evaluate(fs)
        gem = f.evaluate("() => { const k = Object.keys(localStorage).filter(x => /app\\.lernen$/.test(x)); return {schrift: localStorage.getItem('digi.lesen.schrift'), lernen: k.map(x => localStorage.getItem(x)).filter(x => /schrift/.test(x)).length, api: 'schrift' in __nbReader} }")
        ctx.close()
        wt_schrift = [k for k, v in texte if k.startswith("schrift")]
        einf_aa = [k for k, v in texte if k == "soLiestL" and re.search(r"Aa", v)]
        ok2 = v0[0] is None and v1[0] is None and v0[1] == v1[1] and gem["schrift"] is None and gem["lernen"] == 0 and not gem["api"] \
              and not wt_schrift and "setSchrift" not in js and "data-schrift" not in css and not einf_aa
        row("E2", ok2, {"data-schrift / Leseschrift vorher, nach schrift:4": [v0, v1], "gemerkt": gem, "Wörter schrift*": len(wt_schrift), "setSchrift im Code": "setSchrift" in js,
                        "data-schrift im CSS": "data-schrift" in css, "Einführung nennt Aa": bool(einf_aa)})
        # ---------------------------------------------------------------- E3 Inhalt von der App
        ctx, pg, f = oeffnen("complex-numbers", 1366, 768, "de", True)
        vis = "() => { const n = document.querySelector('.l-inhalt'); return !!n && getComputedStyle(n).display !== 'none' && n.getBoundingClientRect().width > 0 }"
        p0 = f.evaluate(vis); pg.evaluate("() => an({digiLeserOeffne: 'inhalt'})"); pg.wait_for_timeout(400); p1 = f.evaluate(vis); ctx.close()
        ctx, pg, f = oeffnen("complex-numbers", 390, 844, "de", True)
        zu = "() => [document.querySelector('.nbrw.l-app').hasAttribute('data-l-inhalt-auf'), !!document.querySelector('.l-blatt')]"
        h0 = f.evaluate(zu); pg.evaluate("() => an({digiLeserOeffne: 'inhalt'})"); pg.wait_for_timeout(450); h1 = f.evaluate(zu)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
        if f.evaluate(zu)[0]: f.evaluate("() => document.querySelector('.l-inhalt-schleier') && document.querySelector('.l-inhalt-schleier').click()"); pg.wait_for_timeout(400)
        f.evaluate("() => document.querySelector('.l-inhalt-griff').click()"); pg.wait_for_timeout(450); h2 = f.evaluate(zu); ctx.close()
        ok3 = p0 and p1 and h1 == [False, False] and h2[0] and "l-ohne-inhalt" not in js and "l-ohne-inhalt" not in css
        row("E3", ok3, {"PC Verzeichnis vorher/nachher": [p0, p1], "Handy [Panel, Blatt] nach 'inhalt'": h1, "Griff öffnet": h2[0], "Code .l-ohne-inhalt": "l-ohne-inhalt" in js or "l-ohne-inhalt" in css})
        b.close()
    # ---------------------------------------------------------------- E4 Namen
    alt_namen = [k for k, v in texte if re.search(r"digi[ -]?App\b|digiStudies|Zentrale|in der App|\bthe app\b|\bin the app\b|digi app|digi-Konto|digi account", v, re.I)]
    neu_namen = [k for k, v in texte if k == "uebenS" and ("digiChemJN Webseite" in v or "digiChemJN Website" in v)]
    nn = sum(len(v) for v in namen.values())
    row("E4", nn == 0 and not alt_namen and len(neu_namen) == 2, {"sichtbar mit altem Namen": nn, "Beispiele": sorted({x for v in namen.values() for x in v})[:4],
                                                                 "Texte mit altem Namen": sorted(set(alt_namen)), "uebenS neu (de, en)": len(neu_namen)})
    row("E5", not fehler, {"Seitenfehler": fehler[:3]})
    print("LESER R13 OK" if not fails else "LESER R13 RED: " + ", ".join(fails)); return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(main())
