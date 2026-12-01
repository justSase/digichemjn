r"""Runde 5 (29.11.2026, Werkstatt N; Sase 05:49 und 06:09) — „VORSCHLAG MACHEN“ IN GOLD, KEINE RÜCKMELDUNGSZEILE.
Im echten Browser an lesen.html aus dist/ (Playwright); eine Stand-in-Elternseite spielt die App (gleiche Herkunft).
    python3 tests/regress/vorschlag_gold.py [--dist dist] [--port 20971] [--bilder ordner]

  G1  Keine Rückmeldungszeile (Sase 06:09: Feedback nur über „Vorschlag machen“): auch in der App mit Konto und mit geschafften
      Kapiteln 1 und 2 steht am Kapitelende keine Frage „Wie verständlich …“, und es geht kein {digiRueckmeldung} an die App
  G2  Gold: beim Zeigen hat das Element einen Rand von 3 px in --dv-gold mit Schein, das Feld einen Rand von 2 px in --dv-gold und einen
      Schatten; --dv-gold = die Werte von K (hell #9a6b00, dunkel #e8b730); Kontrast zum Grund ≥ 3 : 1; der Hinweis „Zeig auf …“
      ist weg, solange das Feld offen ist
Gegenprobe: v1.89t rot in G2. exit 0 = GOLD OK."""
import sys, os, json, threading, functools, http.server, socketserver, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); PA = int(opt('--port', '20971')); BILDER = opt('--bilder')
if BILDER: os.makedirs(BILDER, exist_ok=True)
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
tmp = tempfile.mkdtemp(prefix='vg_')
for x in ('huelle', 'inhalt'): os.symlink(os.path.join(DIST, x), os.path.join(tmp, x))
ELTERN = """<!doctype html><meta charset=utf-8><body style="margin:0;background:#111"><script>
window.got = []; addEventListener('message', function (e) { if (e.data && typeof e.data === 'object' && e.source === document.getElementById('f').contentWindow) got.push(e.data); });
function an(x) { document.getElementById('f').contentWindow.postMessage({digiVorschlagAn: x}, location.origin); }
function stift() { document.getElementById('f').contentWindow.postMessage({digiVorschlagStart: true}, location.origin); }
</script><iframe id=f src="%s" style="width:1366px;height:860px;border:0"></iframe>"""
open(os.path.join(tmp, 'eltern.html'), 'w').write(ELTERN % pfad('complex-numbers'))
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PA), functools.partial(Q, directory=tmp)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = 'http://127.0.0.1:%d' % PA
FREI = "(ks) => { const K = 'digichemjn.' + __nbReader.id + '.reader.'; ks.forEach(i => { localStorage.setItem(K + 'task.t' + i, 'skipped'); localStorage.setItem(K + 'code.t' + i, 'skipped'); }); }"
err = []
def warte_leser(pg):
    for _ in range(150):
        f = pg.frames[1] if len(pg.frames) > 1 else None
        try:
            if f and 'lesen.html' in f.url and f.query_selector('.l-app[data-bereit]'): return f
        except Exception: pass
        pg.wait_for_timeout(200)
    return None
def neu_laden(pg):
    pg.evaluate("() => { got.length = 0; const f = document.getElementById('f'); f.src = f.src; }"); pg.wait_for_timeout(500)
    f = warte_leser(pg); pg.wait_for_timeout(600); return f
def lum(h):
    m = re.match(r'rgba?\((\d+), (\d+), (\d+)', h)
    c = [int(x) / 255 for x in m.groups()]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def kontrast(a, b): x, y = lum(a), lum(b); return (max(x, y) + .05) / (min(x, y) + .05)
with sync_playwright() as P:
    br = P.chromium.launch()
    c = br.new_context(viewport={'width': 1400, 'height': 900}); pg = c.new_page(); pg.on('pageerror', lambda e: err.append(str(e)[:160]))
    pg.goto(B + '/eltern.html'); f = warte_leser(pg)
    f.evaluate(FREI, [1, 2]); f = neu_laden(pg)
    pg.evaluate('() => an(true)'); pg.wait_for_timeout(500)
    zeilen = 0
    for k in (1, 2):
        f.evaluate("(k) => __nbReader.geh('k' + k, 'ende')", k); pg.wait_for_timeout(300)
        zeilen += f.evaluate("(k) => [...document.querySelectorAll('section.l-seite[data-seite=k' + k + '] .l-ende *')].filter(e => /Wie verständlich|How clear/.test(e.textContent) && !e.children.length).length", k)
    rm = [g for g in pg.evaluate('got') if 'digiRueckmeldung' in g]
    row('G1', zeilen == 0 and not rm, 'mit Konto, Kapitel 1 und 2 geschafft: Rückmeldungszeilen %d, {digiRueckmeldung} an die App %d' % (zeilen, len(rm)))
    # R6 Gold
    gold = {}
    for th in ('light', 'dark'):
        f.evaluate("(t) => { localStorage.setItem('digi.thema', t); dispatchEvent(new Event('digi-thema')); }", th); pg.wait_for_timeout(300)
        f.evaluate("() => __nbReader.geh('k1', 'text')"); pg.wait_for_timeout(300)
        pg.evaluate('() => stift()'); pg.wait_for_timeout(300)
        p = f.query_selector('.l-seite:not([hidden]) p.l-lt'); p.scroll_into_view_if_needed(); bb = p.bounding_box(); fr = pg.query_selector('#f').bounding_box()
        pg.mouse.move(2, 2); pg.wait_for_timeout(100)      # erst weg, dann hin: sonst kein pointerover
        pg.mouse.move(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(250)
        hv = f.evaluate("""() => { const e = document.querySelector('.l-wahl-hover'); if (!e) return null; const s = getComputedStyle(e), a = document.querySelector('.l-app');
            return {w: s.outlineWidth, c: s.outlineColor, schein: s.boxShadow, gold: getComputedStyle(a).getPropertyValue('--dv-gold').trim(), grund: getComputedStyle(a).backgroundColor}; }""")
        if BILDER: pg.screenshot(path=os.path.join(BILDER, 'gold-%s-zeigen.png' % th))
        pg.mouse.click(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(300)
        pn = f.evaluate("""() => { const e = document.querySelector('.l-wahl-panel'); if (!e) return null; const s = getComputedStyle(e), h = document.querySelector('.l-wahl-hinweis');
            return {w: s.borderTopWidth, c: s.borderTopColor, schatten: s.boxShadow, flaeche: s.backgroundColor, hinweis_sichtbar: !!(h && h.getClientRects().length)}; }""")
        if BILDER: pg.screenshot(path=os.path.join(BILDER, 'gold-%s-feld.png' % th))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        gold[th] = {'zeigen': hv, 'feld': pn}
        if hv: gold[th]['kontrast'] = round(kontrast(hv['c'], hv['grund']), 2)
    SOLL = {'light': 'rgb(154, 107, 0)', 'dark': 'rgb(232, 183, 48)'}
    ok6 = all(g['zeigen'] and g['feld'] and g['zeigen']['w'] == '3px' and g['zeigen']['c'] == SOLL[th] and g['zeigen']['c'] == g['feld']['c']
              and g['zeigen']['schein'] not in ('', 'none') and g['feld']['w'] == '2px' and 'rgba(0, 0, 0' in g['feld']['schatten']
              and not g['feld']['hinweis_sichtbar'] and g.get('kontrast', 0) >= 3 for th, g in gold.items())
    row('G2', ok6, 'Gold: %s' % json.dumps({k: {'rand': v['zeigen'] and v['zeigen']['w'], 'farbe': v['zeigen'] and v['zeigen']['c'], 'kontrast': v.get('kontrast'),
                                                  'feld': v['feld'] and v['feld']['w'], 'hinweis_bei_feld': v['feld'] and v['feld']['hinweis_sichtbar']} for k, v in gold.items()}, ensure_ascii=False))
    c.close(); br.close()
srv.shutdown()
print('Seitenfehler:', len(err), err[:3])
if err: fails.append('Seitenfehler')
print('GOLD OK' if not fails else 'FAILURES: ' + ', '.join(fails))
sys.exit(1 if fails else 0)
