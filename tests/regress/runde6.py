r"""Runde 6 (29.11.2026, Werkstatt N; Sase) — KEINE TRENNUNG, PLATZ, FELD WIE IM KATALOG, HINWEIS IM KOPF.
Im echten Browser an lesen.html aus dist/ (Playwright), mit den gemeinsamen Prüfungen werkstatt/werkzeug/umbrueche.js und
abgeschnitten.js (Pfad mit --werkzeug, sonst ../../werkzeug von diesem Baum aus gesucht).
    python3 tests/regress/runde6.py [--dist dist] [--port 20991] [--werkzeug ordner] [--nur T,P,F,H] [--bilder ordner]

  T1  Keine Silbentrennung: alle Seiten aller Notebooks, Laptop 1366 / Monitor 1920 / Handy (iPhone 13), hell, jede Seite ganz:
      umbrueche.js getrennt = 0; abgeschnitten.js (alle Regeln) = 0. Ausnahmen mit Grund ([data-ab-ok]): Text nur für Screenreader
      (.l-sr; stufe9i.1 auch die Knopfwörter .l-wort, wenn per clip-path unsichtbar), die weich ausgeblendete Vorschau eines gesperrten Kapitels (.l-vorschau), der waagerecht rollende Code-Editor (.l-zeilen)
  P1  Platz: jede .ipynb ≤ 780 000 B (≥ 20 KB unter 800 000 B); jedes Zeichen der Lesefassungen steht in der Leseschrift
      (toolkit/fonts/newsreader-*.woff2, normal und kursiv)
  F1  Das Feld wie im Katalog: Kopf „Vorschlag machen“, darunter nur der Typ („Absatz“), ohne Text der Stelle; Platzhalter
      „Was soll sich hier ändern?“; Knöpfe rechts in der Reihenfolge Abbrechen, Senden
  H1  Der Hinweis steht im Kopf des Lesers (kein schwebendes Element), in einer Zeile, ganz lesbar (nicht abgeschnitten), Laptop und
      Handy; abgeschnitten.js Regel g „verdeckt-schwebend“ = 0 während der Auswahl; mit {digiVorschlagStart: {hinweis: false}} von der
      App zeigt der Leser keinen eigenen Hinweis (die App zeigt ihren), Esc beendet trotzdem
Gegenprobe: v1.89u rot in T1, P1, F1, H1. exit 0 = RUNDE 6 OK."""
import sys, os, json, glob, html, threading, functools, http.server, socketserver, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); PA = int(opt('--port', '20991')); NUR = opt('--nur', 'T,P,F,H').split(',')
BILDER = opt('--bilder')
if BILDER: os.makedirs(BILDER, exist_ok=True)
WZ = opt('--werkzeug')
if not WZ:
    for c in (os.path.join(ROOT, '..', '..', '..', 'werkzeug'), os.path.join(ROOT, 'werkzeug'), os.path.join(ROOT, '..', 'werkzeug')):
        if os.path.isfile(os.path.join(c, 'umbrueche.js')): WZ = c; break
UM = open(os.path.join(WZ, 'umbrueche.js'), encoding='utf-8').read()
AB = open(os.path.join(WZ, 'abgeschnitten.js'), encoding='utf-8').read()
from playwright.sync_api import sync_playwright
rows, fails = [], []
def row(n, ok, det):
    rows.append((n, ok, det)); print('%-3s %s  %s' % (n, 'ok ' if ok else 'RED', det), flush=True)
    if not ok: fails.append(n)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle(self):
        try: super().handle()
        except (BrokenPipeError, ConnectionResetError): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
TV = sorted(d for d in os.listdir(os.path.join(DIST, 'huelle')) if d[:1].isdigit())[-1]
def ver(nb): return json.load(open(os.path.join(DIST, 'inhalt', nb, 'aktuell.json')))['v']
def pfad(nb, lang='de'): return '/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s' % (TV, nb, ver(nb), lang)
NBS = sorted(x for x in os.listdir(os.path.join(DIST, 'inhalt')) if os.path.isdir(os.path.join(DIST, 'inhalt', x)))
tmp = tempfile.mkdtemp(prefix='r6_')
for x in ('huelle', 'inhalt'): os.symlink(os.path.join(DIST, x), os.path.join(tmp, x))
ELTERN = """<!doctype html><meta charset=utf-8><body style="margin:0;background:#111"><script>
window.got = []; addEventListener('message', function (e) { if (e.data && typeof e.data === 'object') got.push(e.data); });
function an(x) { document.getElementById('f').contentWindow.postMessage({digiVorschlagAn: x}, location.origin); }
function stift(h) { document.getElementById('f').contentWindow.postMessage({digiVorschlagStart: h === false ? {hinweis: false} : true}, location.origin); }
</script><iframe id=f src="%s" style="width:%dpx;height:%dpx;border:0"></iframe>"""
open(os.path.join(tmp, 'eltern.html'), 'w').write(ELTERN % (pfad('complex-numbers'), 1366, 860))
open(os.path.join(tmp, 'eltern-handy.html'), 'w').write(ELTERN % (pfad('complex-numbers'), 390, 760))
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PA), functools.partial(Q, directory=tmp)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = 'http://127.0.0.1:%d' % PA
err = []

# P1 — ohne Browser
if 'P' in NUR:
    gross = {}
    for f in glob.glob(os.path.join(ROOT, 'notebooks', '*', '*.ipynb')):
        gross[os.path.basename(f)] = os.path.getsize(f)
    zu = {k: v for k, v in gross.items() if v > 780000}
    from fontTools.ttLib import TTFont
    txt = ''.join(html.unescape(open(f, encoding='utf-8').read()) for f in glob.glob(os.path.join(DIST, 'inhalt', '*', '*', 'lesefassung.*.html')))
    fehlt = {}
    for fn in ('newsreader-latin-opsz-normal.woff2', 'newsreader-latin-opsz-italic.woff2'):
        cm = set(TTFont(os.path.join(ROOT, 'toolkit', 'fonts', fn)).getBestCmap())
        voll = set(TTFont(os.path.join(ROOT, 'toolkit', 'fonts', 'voll', fn)).getBestCmap()) if os.path.isfile(os.path.join(ROOT, 'toolkit', 'fonts', 'voll', fn)) else cm
        # nur Zeichen, die die volle Schrift hat: was sie nicht hat, zeigte schon vorher die Ersatzschrift
        m = sorted({c for c in txt if ord(c) in voll and ord(c) not in cm})
        if m: fehlt[fn] = ''.join(m[:20])
    row('P1', bool(gross) and not zu and not fehlt, 'Größen %s; über 780 000: %s; Zeichen ohne Glyphe: %s'
        % (', '.join('%s %d' % (k.split('_v')[0][:14], v) for k, v in sorted(gross.items())), zu or 'keine', fehlt or 'keine'))

with sync_playwright() as P:
    br = P.chromium.launch()
    if 'T' in NUR:
        summe = {}; beisp = []
        for gr, kw in (('laptop', {'viewport': {'width': 1366, 'height': 768}}), ('monitor', {'viewport': {'width': 1920, 'height': 1080}}),
                       ('handy', dict(P.devices['iPhone 13']))):
            s = {'getrennt': 0, 'abgeschnitten': 0, 'seiten': 0}
            for nb in NBS:
                c = br.new_context(color_scheme='light', **kw); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on('pageerror', lambda e: err.append(str(e)[:160]))
                pg.goto(B + pfad(nb)); pg.wait_for_selector('.l-app[data-bereit]', state='attached', timeout=60000); pg.wait_for_timeout(700)
                for se in pg.evaluate("() => [...document.querySelectorAll('section.l-seite')].map(s => s.getAttribute('data-seite'))"):
                    pg.evaluate('(s) => __nbReader.geh(s)', se); pg.wait_for_timeout(200)
                    w0, h0 = pg.viewport_size['width'], pg.viewport_size['height']
                    hs = pg.evaluate('() => Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)')
                    pg.set_viewport_size({'width': w0, 'height': min(max(hs, h0), 16000)}); pg.wait_for_timeout(120); pg.evaluate('() => scrollTo(0, 0)')
                    # Ausnahme mit Grund (wie app_mess.py): .l-sr ist Text nur für Screenreader (1 px, clip) — gezählt, aber nicht als Fehler
                    s['sr'] = s.get('sr', 0) + pg.evaluate("() => { const n = document.querySelectorAll('.l-sr').length; document.querySelectorAll('.l-sr').forEach(e => e.setAttribute('data-ab-ok', 'sr')); document.querySelectorAll('.l-wort').forEach(e => { if (getComputedStyle(e).clipPath !== 'none') e.setAttribute('data-ab-ok', 'sr') }); return n; }")
                    u = pg.evaluate(UM); a = pg.evaluate(AB)
                    s['getrennt'] += u['getrennt']; s['abgeschnitten'] += a['n']; s['seiten'] += 1
                    for x in u['liste'][:2] + a['liste'][:2]:
                        if len(beisp) < 6: beisp.append('%s/%s/%s: %s %r' % (gr, nb, se, x.get('grund'), x.get('text', '')[:30]))
                    pg.set_viewport_size({'width': w0, 'height': h0})
                c.close()
            summe[gr] = s
        ok = all(v['getrennt'] == 0 and v['abgeschnitten'] == 0 for v in summe.values())
        row('T1', ok, '%s; Beispiele %s' % (json.dumps(summe), beisp[:4]))
    def rahmen(seite, vp):
        c = br.new_context(viewport=vp); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on('pageerror', lambda e: err.append(str(e)[:160]))
        pg.goto(B + '/' + seite); f = None
        for _ in range(150):
            f = pg.frames[1] if len(pg.frames) > 1 else None
            if f and 'lesen.html' in f.url and f.query_selector('.l-app[data-bereit]'): break
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(600); pg.evaluate('() => an(true)'); pg.wait_for_timeout(300)
        return c, pg, f
    HINWEIS = """() => { const h = document.querySelector('.l-wahl-hinweis'); if (!h || h.hidden) return null;
        const t = h.querySelector('.l-wahl-hinweis-t') || h; const r = t.getBoundingClientRect(), lh = parseFloat(getComputedStyle(t).lineHeight) || 20;
        let fest = false; for (let q = h; q; q = q.parentElement) if (getComputedStyle(q).position === 'fixed') fest = true;
        return {imKopf: !!h.closest('.l-kopf'), fest: fest, zeilen: Math.round(r.height / lh), ganz: t.scrollWidth <= t.clientWidth + 1, text: t.textContent}; }"""
    if 'H' in NUR or 'F' in NUR:
        hs, gs = {}, {}
        F1 = (False, None)
        for name, seite, vp in (('laptop', 'eltern.html', {'width': 1400, 'height': 900}), ('handy', 'eltern-handy.html', {'width': 390, 'height': 780})):
            c, pg, f = rahmen(seite, vp)
            f.evaluate("() => __nbReader.geh('k1', 'text')"); pg.wait_for_timeout(400)
            pg.evaluate('() => stift()'); pg.wait_for_timeout(400)
            hs[name] = f.evaluate(HINWEIS)
            # Regel g an mehreren Stellen der Seite
            g = 0
            for y in (0, 600, 1200, 1800):
                f.evaluate('(y) => scrollTo(0, y)', y); pg.wait_for_timeout(150)
                g += sum(1 for x in f.evaluate(AB)['liste'] if x.get('grund') == 'verdeckt-schwebend')
            gs[name] = g
            if BILDER: pg.screenshot(path=os.path.join(BILDER, 'hinweis-%s.png' % name))
            if name == 'handy' and 'F' in NUR:
                f.evaluate('() => scrollTo(0, 0)'); pg.wait_for_timeout(200)
                pg.keyboard.press('Escape'); pg.wait_for_timeout(200); pg.evaluate('() => stift()'); pg.wait_for_timeout(300)
                p = f.query_selector('.l-seite:not([hidden]) p.l-lt'); p.scroll_into_view_if_needed(); bb = p.bounding_box(); fr = pg.query_selector('#f').bounding_box()
                pg.mouse.click(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(400)
                hf = f.evaluate("""() => { const P = document.querySelector('.l-wahl-panel'); if (!P) return null;
                    const kn = [...P.querySelectorAll('.l-wahl-reihe button')].map(b => b.getBoundingClientRect());
                    return {knoepfe: kn.length, eineReihe: kn.length === 2 && Math.abs(kn[0].top - kn[1].top) < 2, rechts: kn.length ? Math.round(P.getBoundingClientRect().right - kn[kn.length - 1].right) : null}; }""")
                hs['handy-feld'] = hf
            if name == 'laptop' and 'F' in NUR:
                f.evaluate('() => scrollTo(0, 0)'); pg.wait_for_timeout(200)
                p = f.query_selector('.l-seite:not([hidden]) p.l-lt'); p.scroll_into_view_if_needed(); bb = p.bounding_box(); fr = pg.query_selector('#f').bounding_box()
                pg.mouse.move(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(150)
                pg.mouse.click(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(400)
                fe = f.evaluate("""() => { const P = document.querySelector('.l-wahl-panel'); if (!P) return null; const ta = P.querySelector('textarea');
                    const kn = [...P.querySelectorAll('button')].filter(b => b.getClientRects().length); const pr = P.getBoundingClientRect();
                    const kopf = P.querySelector('.l-wahl-kopf'), typ = P.querySelector('.l-wahl-typ'), wahl = document.querySelector('.l-wahl-an');
                    return {kopf: kopf && kopf.textContent, typ: typ && typ.textContent, platz: ta && ta.placeholder,
                      knoepfe: kn.map(b => b.textContent.trim()), rechts: kn.length ? Math.round(pr.right - kn[kn.length - 1].getBoundingClientRect().right) : null,
                      ohneStelle: !!(wahl && !P.textContent.includes(wahl.textContent.trim().slice(0, 30)))}; }""")
                if BILDER: pg.screenshot(path=os.path.join(BILDER, 'feld-laptop.png'))
                okf = bool(fe) and fe['kopf'] == 'Vorschlag machen' and fe['typ'] == 'Absatz' and fe['platz'] == 'Was soll sich hier ändern?' \
                      and fe['knoepfe'][-2:] == ['Abbrechen', 'Senden'] and fe['rechts'] is not None and fe['rechts'] <= 24 and fe['ohneStelle']
                F1 = (okf, fe)
                pg.keyboard.press('Escape'); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
                # ohne eigenen Hinweis (die App zeigt ihren)
                pg.evaluate('() => stift(false)'); pg.wait_for_timeout(300)
                ohne = f.evaluate("() => ({aktiv: document.querySelector('.l-app').getAttribute('data-auswahl') === '1', hinweise: document.querySelectorAll('.l-wahl-hinweis').length})")
                pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
                ohne['esc'] = not f.evaluate("() => document.querySelector('.l-app').getAttribute('data-auswahl') === '1'")
                hs['app-ohne'] = ohne
            c.close()
        if 'F' in NUR:
            hf = hs.get('handy-feld') or {}
            row('F1', F1[0] and hf.get('eineReihe') and hf.get('rechts') is not None and hf['rechts'] <= 24,
                'Feld Laptop: %s; Handy: %s' % (json.dumps(F1[1], ensure_ascii=False), json.dumps(hf)))
        if 'H' in NUR:
            okh = all(hs.get(k) and hs[k]['imKopf'] and not hs[k]['fest'] and hs[k]['zeilen'] == 1 and hs[k]['ganz'] for k in ('laptop', 'handy')) \
                  and all(v == 0 for v in gs.values()) and hs.get('app-ohne', {}).get('aktiv') and hs['app-ohne'].get('hinweise') == 0 and hs['app-ohne'].get('esc')
            row('H1', okh, 'Hinweis %s; verdeckt-schwebend %s' % (json.dumps(hs, ensure_ascii=False), gs))
    br.close()
srv.shutdown()
print('Seitenfehler:', len(err), err[:3])
if err: fails.append('Seitenfehler')
print('RUNDE 6 OK' if not fails else 'FAILURES: ' + ', '.join(fails))
sys.exit(1 if fails else 0)
