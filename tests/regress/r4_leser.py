"""R4 (22.11.2026, Werkstatt R4-Leser) — DER NEUE LESER, je Funktion ein Fall (lesen.html aus dist/, Pyodide vom eigenen Server).
    python3 tests/regress/r4_leser.py [--dist dist] [--nb complex-numbers] [--pyodide DIR] [--ports 20160,20161] [--ohne-code]

Konzept werkstatt/r3-notebook/ABGABE/KONZEPT.md (Sase: „sieht unfassbar gut aus, bitte baue das“). Desktop 1600×1000 und iPhone 13.
  L1  öffnet direkt im Text: Kapitel 1, Überschrift sichtbar, kein Deckblatt, keine Modus-Wahl, kein Start-Knopf
  L2  öffnet an der letzten Stelle (Kapitel + Abschnitt) nach Neuladen
  L3  Kopf: Suchen, Einstellungen (Desktop, Inhalt links); Handy: Leiste unten Inhalt · Suchen · Einstellungen, jede Tippfläche ≥ 44 px
  L4  Inhaltsverzeichnis: alle Kapitel, Abschnitte des offenen Kapitels, gesperrte mit Schloss (kein Ziel ohne Grund), Fortschritt
  L5  Rechenaufgabe: Rückmeldung je Feld („Stimmt“/„Stimmt noch nicht“) + Satz zum Fehler; richtig → gelöst, nächstes Kapitel offen
  L6  Hinweise in Stufen: „Hinweis 1 von n“ → „Hinweis 2 von n“, gemerkt (hint.<t>)
  L7  Überspringen öffnet das nächste Kapitel; „Lösung zeigen“ zeigt die Lösung und zählt als übersprungen
  L8  Programmieraufgabe: Editor mit Zeilennummern; „Ausführen und prüfen“ (Pyodide lokal) → Ausgabe + Prüfliste; Lösung → gelöst
  L9  gesperrtes Kapitel: Grund in einem Satz + zwei Wege; „Übung überspringen und weiterlesen“ öffnet es
  L10 „Kapitel geschafft“ mit „Das Wichtigste“ (Sätze in der Sprache der Seite) und dem nächsten Kapitel
  L11 Fazit und Glossar immer offen; ein Glossar-Wort im Text zeigt seine Erklärung (Randnotiz / Fußnote)
  L12 Suche: Treffer beim Tippen, mit Kapitel und Stelle; ein Treffer führt hin
  L13 Tastatur: / öffnet die Suche, Esc schließt, → nächstes (offenes) Kapitel
  L14 Abbildung: große Zahlen mit Wort, Regler ändert Bild und Zahlen; am Handy jede Beschriftung ≥ 14 px auf dem Bildschirm
  L15 Einstellungen: keine Schriftstufen, kein Hell/Dunkel, keine Genauigkeit (Stufen 7, 9i); Üben-Schalter blendet die Karten aus, Sprache
  L16 Fortschrittscode: zeigen → in einem frischen Browser einfügen → derselbe Stand
  L17 Bewegung nur als Antwort: prefers-reduced-motion → keine Animation, kein weiches Rollen
  L18 Screenreader: Rückmeldung role=status, Felder mit <label>, aria-current im Inhalt, Blätter role=dialog, Fokus im Blatt
  L19 App ↔ Leser (Stand-in der App): digiBereit, digiOrt, digiLernen, digiSprung, digiZurueck; fremde Herkunft ignoriert
  L21 Programmieraufgabe: Fehlerlauf heißt „Noch nicht gelöst“; „Richtig.“ nur einmal; Screenreader-Satz mit ✓
  L20 Fortschritt trägt versuche, zeit, fehler (Schnittstelle R2-Konten)
Gegenprobe: gegen den Bau von R2 (v1.87, Toolkit 2026-11-22a) rot (Deckblatt, kein .l-app). exit 0 = R4-LESER OK."""
import sys, os, json, time, re, threading, functools, http.server, socketserver, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); NB = opt('--nb', 'complex-numbers')
PYO = opt('--pyodide', os.environ.get('DIGICHEM_PYODIDE_DIR', '/root/.cache/digichemjn/pyodide-0.27.7/package'))
PA, PB = [int(x) for x in opt('--ports', '20160,20161').split(',')]
OHNECODE = '--ohne-code' in A
# 27.12.2026 (T Paket 4): die Programmieraufgaben laden numpy; ohne Pyodide mit Paketen läuft L8/L21 nicht (NOT RUN, nicht grün)
import glob as _glob
OHNE_PAKETE = not _glob.glob(os.path.join(PYO, 'numpy*.whl'))
# R5 (23.11.2026): ein Suchwort je Notebook, das mindestens dreimal im deutschen Text steht (behauptete bisher: „Betrag“, nur Complex)
WORT = opt('--wort', {'vorlage': 'Platzhalter', 'intro-modeling': 'Modell', 'sets': 'Menge', 'start-here': 'Küvette',
                      'ml-llm-ai': 'Verlust'}.get(NB, 'Betrag'))
from playwright.sync_api import sync_playwright
rows, fails = [], []
def row(n, ok, det):
    rows.append(n); print('%-4s %s  %s' % (n, 'ok ' if ok else 'RED', str(det)[:230 if ok else 900]), flush=True)
    if not ok: fails.append(n)
V = json.load(open(os.path.join(DIST, 'inhalt', NB, 'aktuell.json')))['v']
TV = sorted(os.listdir(os.path.join(DIST, 'huelle')))[-1]
R = '/huelle/%s/lesen.html?nb=%s&v=%s&lang=de' % (TV, NB, V)
class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.wasm': 'application/wasm', '.js': 'text/javascript'}
    def log_message(self, *a): pass
    def translate_path(self, path):
        m = re.match(r"^/pyodide/[^/]+/(.*)$", path.split("?")[0])
        if m: return os.path.join(PYO, m.group(1))
        return super().translate_path(path)
socketserver.ThreadingTCPServer.allow_reuse_address = True
def serve(d, p):
    s = socketserver.ThreadingTCPServer(('127.0.0.1', p), functools.partial(Q, directory=d)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
tmp = tempfile.mkdtemp(prefix='r4l_')
for x in ('huelle', 'inhalt'): os.symlink(os.path.join(DIST, x), os.path.join(tmp, x))
APP = """<!doctype html><meta charset=utf-8><body style="margin:0"><script>
window.got = []; addEventListener('message', function (e) { if (e.data && typeof e.data === 'object') got.push({o: e.origin, k: Object.keys(e.data)[0], d: e.data}); });
</script><iframe id=f src="%s" style="width:1400px;height:900px;border:0"></iframe>"""
open(os.path.join(tmp, 'app.html'), 'w').write(APP % R)
tmpB = tempfile.mkdtemp(prefix='r4lB_')
open(os.path.join(tmpB, 'fremd.html'), 'w').write(APP % ('http://127.0.0.1:%d%s' % (PA, R)))
sa, sb = serve(tmp, PA), serve(tmpB, PB)
URL = 'http://127.0.0.1:%d%s' % (PA, R)
BEREIT = '.l-app[data-bereit]'
K = "(k) => localStorage.getItem('digichemjn.' + __nbReader.id + '.reader.' + k)"
def neu(b, P, dev='desktop', motion=None):
    kw = dict(P.devices['iPhone 13']) if dev == 'iphone' else {'viewport': {'width': 1600, 'height': 1000}}
    kw['color_scheme'] = 'dark'
    if motion: kw['reduced_motion'] = motion
    c = b.new_context(**kw); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.__fe = []; pg.on('pageerror', lambda e: pg.__fe.append(str(e)))
    return c, pg
def auf(pg, url=URL):
    pg.goto(url)
    try:
        pg.wait_for_selector(BEREIT, state='attached', timeout=30000)
    except Exception:       # Gegenprobe (alter Leser): kein neuer Leser → alle Zeilen rot, ohne Absturz
        alt = pg.evaluate("() => ({deckblatt: !!document.querySelector('.nbrw-cover'), fenster: !!document.querySelector('.nbrw-win')})")
        for n in ['L%d' % i for i in range(1, 22)]:
            row(n, False, 'kein neuer Leser (.l-app[data-bereit]) · alter Leser: %s' % alt)
        print('R4-LESER FAIL (%d Zeilen, %d rot)' % (len(rows), len(set(fails)))); sys.exit(1)
    pg.wait_for_timeout(600)
ANTW = "(t) => JSON.parse(atob(document.querySelector('.nbrw-task[data-task=' + t + ']').getAttribute('data-a')))"
def tippe(pg, t, werte):
    pg.evaluate("(a) => { const el = document.querySelector('.nbrw-task[data-task=' + a[0] + ']'); el.querySelectorAll('input.nbrw-input').forEach((i, k) => { i.value = a[1][k]; i.dispatchEvent(new Event('input', {bubbles: true})); }); }", [t, werte])
    pg.click('.nbrw-task[data-task=%s] .nbrw-check' % t); pg.wait_for_timeout(300)
fe_alle = []
with sync_playwright() as P:
    b = P.chromium.launch()
    c, pg = neu(b, P)
    try:
        auf(pg)
    except Exception as e:
        row('L1', False, 'Leser startet nicht (.l-app[data-bereit] fehlt): %s' % str(e)[:120]); print('R4-LESER FAIL'); sys.exit(1)
    s = pg.evaluate("() => ({seite: __nbReader.seite(), h1: (document.querySelector('.l-seite:not([hidden]) h1') || {}).innerText, cover: !!document.querySelector('.nbrw-cover:not([hidden]),[data-nbrw-act=play]'), mode: !!document.querySelector('.nbrw-mode-opt'), top: document.querySelector('.l-seite:not([hidden]) h1').getBoundingClientRect().top})")
    row('L1', s['seite'] == 'k1' and s['h1'] and not s['cover'] and not s['mode'] and 0 < s['top'] < 400, s)
    # L4 Inhalt (Desktop)
    t = pg.evaluate("() => ({k: document.querySelectorAll('nav.l-inhalt .l-toc > li > .l-toc-a').length, sub: [...document.querySelectorAll('nav.l-inhalt .l-unter-a')].map(b => b.textContent), zu: document.querySelectorAll('nav.l-inhalt .l-toc-a.l-zu').length, zuT: (document.querySelector('nav.l-inhalt .l-toc-a.l-zu') || {}).title, fort: (document.querySelector('.l-inhalt-fuss') || {}).innerText, cur: !!document.querySelector('nav.l-inhalt [aria-current=page]')})")
    row('L4', t['k'] >= 7 and len(t['sub']) >= 4 and t['zu'] >= 1 and bool(t['zuT']) and 'Kapiteln fertig' in (t['fort'] or '') and t['cur'], t)
    # L3 Kopf Desktop
    k = pg.evaluate("() => [...document.querySelectorAll('.l-kopf button')].filter(b => b.offsetParent).map(b => b.innerText.trim() || b.getAttribute('aria-label'))")
    row('L3a', 'Suchen' in ' '.join(k) and 'Einstellungen' in ' '.join(k), k)      # Runde 12: Einstellungen statt Aa
    # L5 Rechenaufgabe: falsch → je Feld + Satz
    a = pg.evaluate(ANTW, 't1')
    if 'f' in a:
        tippe(pg, 't1', [str(x[1] * 10 + 3).replace('.', ',') for x in a['f']])
        r5 = pg.evaluate("() => ({fm: [...document.querySelectorAll('.nbrw-task[data-task=t1] .l-fm')].map(e => e.textContent), r: document.querySelector('.nbrw-task[data-task=t1] .l-rueck').innerText, role: document.querySelector('.nbrw-task[data-task=t1] .l-rueck').getAttribute('role'), inv: [...document.querySelectorAll('.nbrw-task[data-task=t1] input.nbrw-input')].map(i => i.getAttribute('aria-invalid'))})")
        z = json.loads(pg.evaluate(K, 'zahl.task.t1') or '{}')
        ok5a = all(x == 'Stimmt noch nicht' for x in r5['fm']) and 'Noch nicht ganz' in r5['r'] and len(r5['r']) > 40 and all(x == 'true' for x in r5['inv'])
        # L6 Hinweise in Stufen
        hb = pg.query_selector('.nbrw-task[data-task=t1] .nbrw-hintbtn'); h1 = hb.inner_text(); hb.click(); pg.wait_for_timeout(200); h2 = hb.inner_text()
        hs = pg.evaluate("() => document.querySelectorAll('.nbrw-task[data-task=t1] .l-hinweise li').length")
        row('L6', 'Hinweis 1 von' in h1 and ('Hinweis 2 von' in h2 or 'verbergen' in h2) and hs == 1 and pg.evaluate(K, 'hint.t1') == '1', [h1, h2, hs])
        tippe(pg, 't1', [str(x[1]).replace('.', ',') for x in a['f']])
        r5b = pg.evaluate("() => ({st: document.querySelector('.nbrw-task[data-task=t1]').getAttribute('data-st'), fm: [...document.querySelectorAll('.nbrw-task[data-task=t1] .l-fm')].map(e => e.textContent), offen: __nbReader.kapOffen(1), z: localStorage.getItem('digichemjn.' + __nbReader.id + '.reader.zahl.task.t1')})")
        z = json.loads(r5b['z'] or '{}')
        row('L5', ok5a and r5b['st'] == 'solved' and all(x == 'Stimmt' for x in r5b['fm']) and r5b['offen'], {'falsch': r5, 'richtig': r5b})
        row('L20', z.get('versuche') == 2 and z.get('zeit', -1) >= 0 and 'fehler' not in z, z)
    else:
        row('L5', False, 'Aufgabe t1 ist eine Auswahl (dieser Test erwartet Felder): --nb complex-numbers')
    # L10 Kapitel geschafft
    pg.evaluate("() => __nbReader.geh('k1', 'ende')"); pg.wait_for_timeout(400)
    e = pg.evaluate("() => { const e = document.querySelector('.l-seite:not([hidden]) .l-ende'); return {h: e.querySelector('h2').innerText, w: [...e.querySelectorAll('.l-wichtig li')].map(l => l.innerText), weiter: !!e.querySelector('button.l-naechstes')}; }")
    en = [x for x in e['w'] if re.search(r'\b(the|and|is|of)\b', x)]
    # R5 (23.11.2026): 1–3 Sätze (behauptete bisher 2–3: die Vorlage zeigt bewusst „die eine Aussage“ als Platzhalter)
    row('L10', 'geschafft' in e['h'] and 1 <= len(e['w']) <= 3 and not en and e['weiter'], e)
    # L13 Tastatur
    pg.click('.l-seite:not([hidden]) h1', position={'x': 5, 'y': 5}); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(400); s2 = pg.evaluate("() => __nbReader.seite()")
    pg.keyboard.press('/'); pg.wait_for_timeout(300); d1 = pg.evaluate("() => !!document.querySelector('.l-blatt-suche') && document.activeElement.type === 'search'")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); d2 = pg.evaluate("() => !document.querySelector('.l-blatt')")
    row('L13', s2 == 'k2' and d1 and d2, [s2, d1, d2])
    # L12 Suche
    pg.evaluate("() => __nbReader.oeffne('suche')"); pg.wait_for_timeout(100); pg.keyboard.type(WORT); pg.wait_for_timeout(300)
    tr = pg.evaluate("() => [...document.querySelectorAll('.l-treffer-a')].map(a => a.querySelector('.l-wo').innerText)")
    pg.click('.l-treffer-a'); pg.wait_for_timeout(500)
    row('L12', len(tr) >= 3 and all(re.search(r'Kapitel \d|Fazit|Über', x) for x in tr[:5]) and pg.evaluate("() => !document.querySelector('.l-blatt')"), tr[:4])
    # L11 Fazit + Glossar
    pg.evaluate("() => __nbReader.geh('fazit')"); pg.wait_for_timeout(300)
    f11 = pg.evaluate("() => ({seite: __nbReader.seite(), gl: document.querySelectorAll('.l-glossar dt').length})")
    pg.evaluate("() => __nbReader.geh('k1')"); pg.wait_for_timeout(300)
    g = pg.query_selector('.l-seite:not([hidden]) .l-glos')
    gn = None
    if g:
        g.click(); pg.wait_for_timeout(300)
        gn = pg.evaluate("() => { const n = document.querySelector('.l-seite:not([hidden]) .l-notiz-g'); return n && n.offsetParent ? n.innerText.slice(0, 80) : null; }")
    row('L11', f11['seite'] == 'fazit' and f11['gl'] >= 5 and bool(gn), [f11, gn])
    # L7 Überspringen / Lösung (frischer Browser)
    c.close(); c, pg = neu(b, P); auf(pg)
    pg.click('.nbrw-task[data-task=t1] .nbrw-skipbtn'); pg.wait_for_timeout(300)
    s7 = [pg.evaluate(K, 'task.t1'), pg.evaluate("() => __nbReader.kapOffen(1)")]
    pg.evaluate("() => __nbReader.geh('k2', 'uebung')"); pg.wait_for_timeout(300)
    for _i in range(6):                     # Runde 7 (10.12.2026): „Lösung zeigen“ erst nach dem letzten Hinweis
        if pg.query_selector('.nbrw-task[data-task=t2] .nbrw-solbtn'): break
        pg.click('.nbrw-task[data-task=t2] .nbrw-hintbtn'); pg.wait_for_timeout(200)
    pg.click('.nbrw-task[data-task=t2] .nbrw-solbtn'); pg.wait_for_timeout(300)
    s7b = [pg.evaluate(K, 'task.t2'), pg.evaluate("() => { const s = document.querySelector('.nbrw-task[data-task=t2] .l-loesung'); return s && !s.hidden ? s.innerText.slice(0, 60) : null; }")]
    row('L7', s7 == ['skipped', True] and s7b[0] == 'skipped' and bool(s7b[1]), [s7, s7b])
    # L9 gesperrtes Kapitel (k3 wartet auf t2? t2 ist jetzt übersprungen → k4 wartet auf t3)
    pg.evaluate("() => __nbReader.geh('k4')"); pg.wait_for_timeout(300)
    l9 = pg.evaluate("() => { const z = document.querySelector('.l-seite:not([hidden]) .l-zu-seite'); return z && !z.hidden ? {h: z.querySelector('h2').innerText, p: z.querySelector('.l-weg-frei p').innerText, b: [...z.querySelectorAll('.l-weg-frei button')].map(b => b.innerText), text: document.querySelector('.l-seite:not([hidden]) .l-text').hidden} : null; }")
    ok9 = bool(l9) and 'öffnet sich nach' in l9['h'] and len(l9['b']) == 2 and l9['text']
    if l9: pg.click('.l-seite:not([hidden]) .l-zu-seite .l-knopf:not(.l-haupt)'); pg.wait_for_timeout(400)
    row('L9', ok9 and pg.evaluate("() => __nbReader.kapOffen(3) && !document.querySelector('.l-seite:not([hidden]) .l-text').hidden"), l9)
    # L2 letzte Stelle
    pg.evaluate("() => __nbReader.geh('k2', 'abbildung')"); pg.wait_for_timeout(1700)
    pg.goto('http://127.0.0.1:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de' % (PA, TV, NB, V)); pg.wait_for_selector(BEREIT, state='attached'); pg.wait_for_timeout(700)
    o2 = pg.evaluate("() => [__nbReader.seite(), __nbReader.ort() && __nbReader.ort().abschnitt, document.querySelector('.l-seite:not([hidden]) .l-abb').getBoundingClientRect().top]")
    row('L2', o2[0] == 'k2' and o2[1] == 'abbildung' and -50 < o2[2] < 300, o2)
    # L16 Fortschrittscode
    pg.evaluate("() => __nbReader.oeffne('aa')"); pg.wait_for_timeout(200)
    pg.click('.l-blatt-aa .l-knopf >> text=Fortschrittscode zeigen'); pg.wait_for_timeout(600)
    code = pg.evaluate("() => (document.querySelector('.l-pcode') || {}).textContent")
    stand = [pg.evaluate(K, 'task.t1'), pg.evaluate(K, 'task.t2'), pg.evaluate(K, 'task.t3')]
    c.close(); c, pg = neu(b, P); auf(pg)
    pg.evaluate("() => __nbReader.oeffne('aa')"); pg.wait_for_timeout(200)
    if code:
        pg.fill('.l-blatt-aa .l-eingabe', code); pg.click('.l-blatt-aa .l-knopf >> text=Aus Code wiederherstellen'); pg.wait_for_timeout(600)
    stand2 = [pg.evaluate(K, 'task.t1'), pg.evaluate(K, 'task.t2'), pg.evaluate(K, 'task.t3')]
    row('L16', bool(code) and stand == stand2 and stand[0] == 'skipped', [code and code[:20], stand, stand2])
    # L15 Einstellungen (27.12.2026, T Paket 4: Stufe 7 ohne Schriftgröße, Stufe 9i ohne Genauigkeit, Runde 4 ohne hell/dunkel):
    # keine Schriftstufen, kein Schalter hell/dunkel, „Üben“ blendet die Rechenkarten aus, Sprache wählbar
    fs = pg.evaluate("() => document.querySelectorAll('.l-blatt-aa .l-gross, .l-blatt-aa .l-klein').length")
    # 29.11.2026 (Runde 4, Sase 04:48): behauptete bisher „Aa schaltet hell/dunkel und schreibt digi.thema“. Jetzt: es gibt
    # im Aa-Fenster keinen Schalter hell/dunkel mehr (die Umgebung bzw. die App bestimmt)
    th = pg.evaluate("() => document.querySelector('.l-app').getAttribute('data-nbrw-theme')")
    th2 = [pg.evaluate("() => document.querySelectorAll('.l-blatt-aa [data-v=light], .l-blatt-aa [data-v=dark]').length")]
    pg.click('.l-blatt-aa .l-schalter >> nth=0'); pg.wait_for_timeout(200)
    ueb = pg.evaluate("() => getComputedStyle(document.querySelector('.l-seite:not([hidden]) [data-nur=rechnen]')).display")
    pg.click('.l-blatt-aa .l-schalter >> nth=0'); pg.wait_for_timeout(200)
    gen = pg.evaluate("() => document.querySelectorAll('.l-blatt-aa [data-v=strict], .l-blatt-aa [data-v=gentle]').length")
    sp = pg.evaluate("() => !!document.querySelector('.l-blatt-aa [data-v=en]')")
    row('L15', fs == 0 and th2[0] == 0 and th in ('dark', 'light') and ueb == 'none' and gen == 0 and sp,
        {'schriftstufen': fs, 'thema': [th] + th2, 'rechnen_aus': ueb, 'genauigkeit': gen, 'sprache': sp})
    pg.keyboard.press('Escape')
    # L18 Screenreader-Grundlagen
    a18 = pg.evaluate("""() => ({lab: [...document.querySelectorAll('.l-seite:not([hidden]) input.nbrw-input')].every(i => i.labels && i.labels.length),
        rueck: [...document.querySelectorAll('.l-rueck')].every(r => r.getAttribute('role') === 'status'), cur: !!document.querySelector('.l-inhalt [aria-current=page]'),
        main: !!document.querySelector('main.l-lesen'), nav: !!document.querySelector('nav.l-inhalt[aria-label]'), math: document.querySelectorAll('[role=math]').length,
        knopf: [...document.querySelectorAll('.l-app button')].filter(b => b.offsetParent && !(b.innerText.trim() || b.getAttribute('aria-label'))).length})""")
    pg.evaluate("() => __nbReader.oeffne('aa')"); pg.wait_for_timeout(200)
    dlg = pg.evaluate("() => { const d = document.querySelector('.l-blatt'); return d && d.getAttribute('role') === 'dialog' && d.getAttribute('aria-modal') === 'true' && d.contains(document.activeElement); }")
    for _ in range(40): pg.keyboard.press('Tab')
    falle = pg.evaluate("() => document.querySelector('.l-blatt').contains(document.activeElement)")
    pg.keyboard.press('Escape')
    row('L18', a18['lab'] and a18['rueck'] and a18['cur'] and a18['main'] and a18['nav'] and a18['math'] > 0 and a18['knopf'] == 0 and dlg and falle, dict(a18, dialog=dlg, fokusfalle=falle))
    fe_alle += pg.__fe; c.close()
    # L3b/L14 Handy
    c, pg = neu(b, P, 'iphone'); auf(pg)
    u = pg.evaluate("() => [...document.querySelectorAll('.l-unten button')].map(b => [b.innerText.replace(/\\n/g, ' '), Math.round(b.getBoundingClientRect().height), Math.round(b.getBoundingClientRect().width)])")
    kl = pg.evaluate("() => [...document.querySelectorAll('.l-app button, .l-app input, .l-app a')].filter(b => b.offsetParent && b.getBoundingClientRect().width > 0).filter(b => { const r = b.getBoundingClientRect(); return r.height < 44 && !b.closest('.l-lt,.l-mt,dd,dt,.l-hinweise,.l-abb-fuss .l-link') && b.type !== 'range'; }).map(b => b.className + ':' + Math.round(b.getBoundingClientRect().height)).slice(0, 8)")
    row('L3b', len(u) == 3 and all(x[1] >= 44 for x in u) and [x[0] for x in u] == ['Inhalt', 'Suchen', 'Einstellungen'] and not kl, {'unten': u, 'zu_klein': kl})
    pg.evaluate("() => __nbReader.geh('k1', 'abbildung')"); pg.wait_for_timeout(600)
    z0 = pg.evaluate("() => [document.querySelector('.l-seite:not([hidden]) .l-ablesen').innerText, document.querySelector('.l-seite:not([hidden]) .l-abb-bild').innerHTML.length]")
    pg.evaluate("() => { const r = document.querySelector('.l-seite:not([hidden]) .l-range'); r.value = String(+r.min); r.dispatchEvent(new Event('input', {bubbles: true})); }"); pg.wait_for_timeout(500)
    z1 = pg.evaluate("() => [document.querySelector('.l-seite:not([hidden]) .l-ablesen').innerText, document.querySelector('.l-seite:not([hidden]) .l-abb-bild').innerHTML.length]")
    sv = pg.evaluate("() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-abb svg text')].filter(t => t.style.display !== 'none' && t.textContent.trim() && t.getBoundingClientRect().width > 0).map(t => { const m = t.getScreenCTM(); return parseFloat(getComputedStyle(t).fontSize) * Math.hypot(m.a, m.b); })")
    nz = pg.evaluate("() => document.querySelectorAll('.l-seite:not([hidden]) .l-zahl b').length")
    row('L14', nz >= 2 and z0[0] != z1[0] and z0[1] != z1[1] and sv and min(sv) >= 13.95, {'zahlen': nz, 'vorher': z0[0][:40], 'nachher': z1[0][:40], 'svg_min_px': round(min(sv), 1) if sv else None, 'svg_n': len(sv)})
    fe_alle += pg.__fe; c.close()
    # L17 reduced motion
    c, pg = neu(b, P, motion='reduce'); auf(pg)
    pg.evaluate("() => __nbReader.oeffne('suche')"); pg.wait_for_timeout(100)
    an = pg.evaluate("() => [...document.querySelectorAll('.l-app *')].filter(e => { const s = getComputedStyle(e); return (s.animationName !== 'none' && parseFloat(s.animationDuration) > 0) || parseFloat(s.transitionDuration) > 0; }).length")
    row('L17', an == 0, '%d Elemente mit Animation/Übergang' % an)
    fe_alle += pg.__fe; c.close()
    # L8 Programmieraufgabe (Pyodide lokal)
    if not OHNECODE and OHNE_PAKETE:
        row('L8', False, 'NOT RUN: keine Pyodide mit Paketen (numpy*.whl) in %s' % PYO)
    if not OHNECODE and not OHNE_PAKETE:
        # 27.12.2026: sets statt Vorlage; die Vorlage merkt sich seit 1.94 (n2) keinen Fortschritt und zeigt keine Marke „Noch nicht gelöst“
        c, pg = neu(b, P); auf(pg, URL.replace('nb=' + NB, 'nb=sets').replace('v=' + V, 'v=' + json.load(open(os.path.join(DIST, 'inhalt', 'sets', 'aktuell.json')))['v']))
        pg.evaluate("() => __nbReader.geh('k1', 'code')"); pg.wait_for_timeout(300)
        nrs = pg.evaluate("() => document.querySelector('.l-seite:not([hidden]) .l-code .l-nrs').textContent.split('\\n').length")
        pg.click('.l-seite:not([hidden]) .nbrw-run')
        pg.wait_for_function("() => { const a = document.querySelector('.l-seite:not([hidden]) .l-code .l-ausgabe'); return a && !a.hidden; }", timeout=120000)
        a1 = pg.evaluate("() => ({t: document.querySelector('.l-seite:not([hidden]) .l-code .l-ausgabe .l-ek').innerText, li: document.querySelectorAll('.l-seite:not([hidden]) .l-code .l-tests li').length, st: document.querySelector('.nbrw-copy[data-task=t1]').getAttribute('data-st'), pille: document.querySelector('.l-seite:not([hidden]) .l-code .l-pille').innerText})")
        sol = pg.evaluate("() => { const s = document.querySelector('script[data-nbrw-daten]'), d = s ? JSON.parse(s.textContent) : window.DIGICHEMJN.daten; const c = (d.code || []).filter(x => x.task === 't1')[0]; const l = c && c.loesung && c.loesung.code; return l ? (l.de || l.en || l) : null; }")
        if sol:
            pg.fill('.l-seite:not([hidden]) .l-code textarea', sol); pg.click('.l-seite:not([hidden]) .nbrw-run')
            pg.wait_for_function("() => document.querySelector('.nbrw-copy[data-task=t1]').getAttribute('data-st') === 'solved' || /Fertig|Done/.test(document.querySelector('.l-seite:not([hidden]) .l-code .l-runst').textContent)", timeout=60000)
            pg.wait_for_timeout(300)
        a2 = pg.evaluate("() => ({st: document.querySelector('.nbrw-copy[data-task=t1]').getAttribute('data-st'), ok: [...document.querySelectorAll('.l-seite:not([hidden]) .l-code .l-tests li.l-ok')].length, py: (performance.getEntriesByType('resource').filter(e => /pyodide/.test(e.name))[0] || {}).name, rueck: document.querySelector('.l-seite:not([hidden]) .l-code .l-rueck').innerText, fb: document.querySelector('.nbrw-copy[data-task=t1] .nbrw-fb').textContent})")
        # L21: ein Lauf mit Fehler heißt „Noch nicht gelöst“ (nicht „Aufgegeben“); die Rückmeldung sagt „Richtig.“ nur einmal,
        # der Satz für Screenreader beginnt mit ✓ (Vertrag der E40-Tests)
        row('L21', a1['pille'] == 'Noch nicht gelöst' and a2['rueck'].count('Richtig') + a2['rueck'].count('Correct') == 1 and a2['fb'].startswith('\u2713') and 'Correct. Correct' not in a2['fb'],
            {'pille_nach_fehler': a1['pille'], 'rueck': a2['rueck'][:80], 'fb': a2['fb'][:60]})
        row('L8', nrs >= 3 and a1['li'] >= 2 and 'Prüfungen' in a1['t'] and a2['st'] == 'solved' and a2['ok'] >= 2 and '/pyodide/' in (a2['py'] or ''), {'zeilennummern': nrs, 'erst': a1, 'loesung': a2})
        fe_alle += pg.__fe; c.close()
    # L19 App ↔ Leser (Stand-in der App: Elternseite gleicher Herkunft; fremde Herkunft = anderer Port, anderer Host)
    c = b.new_context(viewport={'width': 1440, 'height': 960}); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.__fe = []; pg.on('pageerror', lambda e: pg.__fe.append(str(e)))
    pg.goto('http://127.0.0.1:%d/app.html' % PA)
    f = None
    for _ in range(150):
        f = pg.frames[1] if len(pg.frames) > 1 else None
        if f and f.query_selector(BEREIT): break
        time.sleep(0.2)
    pg.wait_for_timeout(800)
    got = pg.evaluate('got'); ks = [g['k'] for g in got]
    # Vertrag seit Stufe 9e/7 (umgestellt 27.12.2026, Dirigent): vor {digiLernen} kein {digiFortschritt}; konto:true → der ganze
    # Stand (voll); konto:false → nie einer (eigener Kontext unten); eine geschickte Schriftgröße bleibt ohne Feld und Wirkung
    fs0 = f.evaluate("() => getComputedStyle(document.querySelector('.l-seite:not([hidden]) p.l-lt')).fontSize")
    pg.evaluate("() => document.getElementById('f').contentWindow.postMessage({digiLernen: {rechnen: true, code: false, genauigkeit: 'gentle', schrift: 4, thema: 'light', sprache: 'de', konto: true}}, location.origin)"); pg.wait_for_timeout(1200)
    voll = [g['d']['digiFortschritt'] for g in pg.evaluate('got') if g['k'] == 'digiFortschritt']
    fs1 = f.evaluate("() => getComputedStyle(document.querySelector('.l-seite:not([hidden]) p.l-lt')).fontSize")
    l = f.evaluate("() => ({st: __nbReader.einstellungen(), zur: !!document.querySelector('.l-zurueck'), aa: !document.querySelector('.l-blatt') })")
    pg.evaluate("() => document.getElementById('f').contentWindow.postMessage({digiSprung: {kapitel: 1, abschnitt: 'uebung'}}, location.origin)"); pg.wait_for_timeout(1500)
    sp = f.evaluate("() => __nbReader.seite()")
    got = pg.evaluate('got'); orte = [g['d']['digiOrt'] for g in got if g['k'] == 'digiOrt']
    f.click('.l-zurueck'); pg.wait_for_timeout(300); zur = any(g['k'] == 'digiZurueck' for g in pg.evaluate('got'))
    v19 = {'vorher': ks.count('digiFortschritt'), 'voll': [bool(x.get('voll')) and x.get('nb') == NB and isinstance(x.get('stand'), dict) for x in voll], 'schrift': [fs0, fs1]}
    ok19 = 'digiBereit' in ks and 'digiFortschritt' not in ks and any(v19['voll']) and 'schrift' not in l['st'] and fs0 == fs1 and l['st']['code'] is False and l['st']['app'] and l['zur'] and sp == 'k1' and any(o.get('abschnitt') == 'uebung' and o.get('kapitel') == 1 for o in orte) and zur
    c.close()
    # konto:false: auch nach einer Eingabe geht kein Stand an die App
    c = b.new_context(viewport={'width': 1440, 'height': 960}); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
    pg.goto('http://127.0.0.1:%d/app.html' % PA)
    for _ in range(150):
        f = pg.frames[1] if len(pg.frames) > 1 else None
        if f and f.query_selector(BEREIT): break
        time.sleep(0.2)
    pg.wait_for_timeout(800)
    pg.evaluate("() => document.getElementById('f').contentWindow.postMessage({digiLernen: {rechnen: true, code: true, thema: 'dark', sprache: 'de', konto: false}}, location.origin)"); pg.wait_for_timeout(500)
    f.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(300)
    f.evaluate("() => { const t = document.querySelector('.nbrw-task[data-task=t1]'); t.querySelectorAll('input.nbrw-input').forEach(i => { i.value = '77'; i.dispatchEvent(new Event('input', {bubbles: true})); }); t.querySelector('.nbrw-check').click(); }"); pg.wait_for_timeout(1500)
    v19['gast'] = sum(g['k'] == 'digiFortschritt' for g in pg.evaluate('got')); v19['gast_geprueft'] = f.evaluate("() => (document.querySelector('.nbrw-task[data-task=t1]') || {getAttribute: () => ''}).getAttribute('data-st')")
    ok19 = ok19 and v19['gast'] == 0 and v19['gast_geprueft'] == 'wrong'
    c.close()
    c = b.new_context(viewport={'width': 1440, 'height': 960}); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
    pg.goto('http://localhost:%d/fremd.html' % PB)
    for _ in range(150):
        f = pg.frames[1] if len(pg.frames) > 1 else None
        if f and f.query_selector(BEREIT): break
        time.sleep(0.2)
    pg.wait_for_timeout(600)
    pg.evaluate("() => document.getElementById('f').contentWindow.postMessage({digiLernen: {rechnen: false, code: false, schrift: 1}, digiSprung: {kapitel: 7}}, '*')"); pg.wait_for_timeout(400)
    fremd = f.evaluate("() => ({st: __nbReader.einstellungen(), seite: __nbReader.seite()})"); gotF = pg.evaluate('got')
    row('L19', ok19 and fremd['st']['app'] is False and fremd['st']['rechnen'] and fremd['seite'] != 'k7' and not gotF, {'gemeldet': sorted(set(ks)), 'stand': v19, 'lernen': l, 'sprung': sp, 'ort': orte[-1:], 'zurueck': zur, 'fremd': fremd, 'an_fremd': len(gotF)})
    c.close(); b.close()
sa.shutdown(); sb.shutdown()
if fe_alle: print('Seitenfehler:', fe_alle[:3]); fails.append('Seitenfehler')
print('R4-LESER %s (%d Zeilen, %d rot)' % ('OK' if rows and not fails else 'FAIL', len(rows), len(set(fails))))
sys.exit(0 if rows and not fails else 1)
