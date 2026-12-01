r"""Runde 5 (29.11.2026, Werkstatt N) — EIN VORSCHLAGSWEG IN DER APP: der Stift der App startet die Auswahl im Leser.
Im echten Browser an lesen.html aus dist/ (Playwright); eine Stand-in-Elternseite spielt die App (gleiche Herkunft).
    python3 tests/regress/vorschlag_start.py [--dist dist] [--port 20961]

  V1  In der App (Rahmen) meldet der Leser beim Laden {digiVorschlagStartOk: true} — genau einmal; allein (ohne Rahmen) keine Meldung
  V2  {digiVorschlagStart: true} ohne vorheriges {digiVorschlagAn: true} startet nichts
  V3  Nach {digiVorschlagAn: true}: kein eigener Knopf „Vorschlag machen“ im Kopf (Desktop 1366) und in der Leiste unten (Handy 390)
  V4  {digiVorschlagStart: true} von einem fremden Fenster (Geschwister-iframe, nicht die App) startet nichts
  V5  {digiVorschlagStart: true} von der App startet die Auswahl (wie der eigene Knopf): Hinweis da, Klick auf einen Absatz öffnet
      das Feld, Senden gibt {digiVorschlag: {bereich: "notebooks", text, element}} an die App; Esc beendet
  V6  Allein (Download, ohne App): kein Knopf „Vorschlag machen“
  V7  Bausteine: auf jeder Seite von Complex (Einführung, Kapitel 1–7, Fazit, Quellen; de und en) trägt jedes wählbare Element
      während der Auswahl data-baustein mit einem gültigen Schlüssel (nb-titel, nb-kapitel, nb-absatz, nb-abbildung, nb-uebung,
      nb-code, nb-formel, nb-gliederung), sein Name beginnt mit dem allgemeinen Namen des Schlüssels und ist ≤ 120 Zeichen; der
      Vorschlag aus V5 trägt element.baustein und element.name
Gegenprobe: v1.89t (Runde 4) rot in V1, V3, V5, V7. exit 0 = EIN VORSCHLAGSWEG."""
import sys, os, json, threading, functools, http.server, socketserver, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); PA = int(opt('--port', '20961'))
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
tmp = tempfile.mkdtemp(prefix='vs_')
for x in ('huelle', 'inhalt'): os.symlink(os.path.join(DIST, x), os.path.join(tmp, x))
ELTERN = """<!doctype html><meta charset=utf-8><body style="margin:0;background:#111"><script>
window.got = []; addEventListener('message', function (e) { if (e.data && typeof e.data === 'object' && e.source === document.getElementById('f').contentWindow) got.push(e.data); });
function an(x) { document.getElementById('f').contentWindow.postMessage({digiVorschlagAn: x}, location.origin); }
function stift() { document.getElementById('f').contentWindow.postMessage({digiVorschlagStart: true}, location.origin); }
</script><iframe id=f src="%s" style="width:%dpx;height:%dpx;border:0"></iframe>
<iframe id=g srcdoc="<script>function fremd(){ parent.frames[0].postMessage({digiVorschlagStart: true}, '*'); }</script>" style="width:1px;height:1px;border:0"></iframe>"""
open(os.path.join(tmp, 'eltern.html'), 'w').write(ELTERN % (pfad('complex-numbers'), 1366, 860))
open(os.path.join(tmp, 'eltern-handy.html'), 'w').write(ELTERN % (pfad('complex-numbers'), 390, 800))
open(os.path.join(tmp, 'eltern-en.html'), 'w').write(ELTERN % (pfad('complex-numbers', 'en'), 1366, 860))
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PA), functools.partial(Q, directory=tmp)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = 'http://127.0.0.1:%d' % PA
SICHTBAR = "() => [...document.querySelectorAll('.l-vorschlag')].filter(b => b.getClientRects().length && getComputedStyle(b).visibility !== 'hidden').length"
AKTIV = "() => document.querySelector('.l-app').getAttribute('data-auswahl') === '1'"
err = []
def rahmen(br, seite, vp):
    c = br.new_context(viewport=vp); pg = c.new_page()
    pg.on('pageerror', lambda e: err.append(str(e)[:160]))
    pg.goto(B + '/' + seite)
    f = None
    for _ in range(150):
        f = pg.frames[1] if len(pg.frames) > 1 else None
        if f and 'lesen.html' in f.url and f.query_selector('.l-app[data-bereit]'): break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(700)
    return c, pg, f
with sync_playwright() as P:
    br = P.chromium.launch()
    # V6 / V1 allein
    c = br.new_context(viewport={'width': 1366, 'height': 860}); pg = c.new_page()
    pg.goto(B + pfad('complex-numbers')); pg.wait_for_selector('.l-app[data-bereit]', state='attached', timeout=60000); pg.wait_for_timeout(500)
    allein = pg.evaluate(SICHTBAR); c.close()
    c, pg, f = rahmen(br, 'eltern.html', {'width': 1400, 'height': 900})
    ok_meld = [g for g in pg.evaluate('got') if 'digiVorschlagStartOk' in g]
    row('V1', len(ok_meld) == 1 and ok_meld[0].get('digiVorschlagStartOk') is True,
        'Meldungen {digiVorschlagStartOk} in der App: %d (Inhalt %s)' % (len(ok_meld), ok_meld[:1]))
    pg.evaluate('() => stift()'); pg.wait_for_timeout(300)
    v2 = f.evaluate(AKTIV)
    row('V2', not v2, 'ohne {digiVorschlagAn}: Auswahl aktiv nach Stift = %s' % v2)
    pg.evaluate('() => an(true)'); pg.wait_for_timeout(400)
    kopf = f.evaluate(SICHTBAR)
    pg.evaluate("() => document.getElementById('g').contentWindow.fremd()"); pg.wait_for_timeout(300)
    v4 = f.evaluate(AKTIV)
    row('V4', not v4, 'Stift aus einem fremden Fenster (Geschwister-iframe): Auswahl aktiv = %s' % v4)
    f.evaluate("() => __nbReader.geh('k1', 'text')"); pg.wait_for_timeout(500)
    pg.evaluate('() => stift()'); pg.wait_for_timeout(300)
    aktiv = f.evaluate(AKTIV); hinweis = bool(f.query_selector('.l-wahl-hinweis'))
    p = f.query_selector('.l-seite:not([hidden]) p.l-lt'); p.scroll_into_view_if_needed(); bb = p.bounding_box(); fr = pg.query_selector('#f').bounding_box()
    pg.mouse.move(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(150)
    pg.mouse.click(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(300)
    ta = f.query_selector('.l-wahl-panel textarea'); gesendet = []
    if ta:
        ta.fill('Bitte diesen Satz kürzen.'); f.query_selector('.l-wahl-panel .l-haupt').click(); pg.wait_for_timeout(2500)
        gesendet = [g['digiVorschlag'] for g in pg.evaluate('got') if 'digiVorschlag' in g]
    m = gesendet[-1] if gesendet else {}
    pg.evaluate('() => stift()'); pg.wait_for_timeout(300); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)   # Taste im Fenster der App: der Hinweis hat den Fokus
    esc_aus = not f.evaluate(AKTIV)
    row('V5', aktiv and hinweis and bool(ta) and m.get('bereich') == 'notebooks' and m.get('text', '').startswith('Bitte') and bool((m.get('element') or {}).get('selektor')) and esc_aus,
        'Stift der App: Auswahl aktiv %s, Hinweis %s, Feld %s, Vorschlag an die App %d (bereich %r), Esc beendet %s'
        % (aktiv, hinweis, bool(ta), len(gesendet), m.get('bereich'), esc_aus))
    EL5 = m.get('element') or {}
    # V7: alle Seiten, beide Sprachen — Auswahl an, data-baustein und Name je wählbarem Element
    V7 = r'''(gueltig) => { const B = window.__nbAuswahl && window.__nbAuswahl.BAUSTEINE; if (!B) return {fehler: ['keine BAUSTEINE'], n: 0, arten: {}};
      const S = document.querySelector('.l-seite:not([hidden])'); const f = [], arten = {}; let n = 0;
      const el = [...document.querySelectorAll(window.__nbAuswahl.WAEHLBAR + ',' + window.__nbAuswahl.WAEHLBAR_EXTRA)].filter(e => !e.closest('[hidden]') && (S.contains(e) || e.closest('.l-kopf,nav.l-inhalt')));
      const de = document.querySelector('.l-app').getAttribute('data-nbrw-lang') !== 'en';
      for (const e of el) { const k = e.getAttribute('data-baustein'); if (!k) continue; n++;
        const b = __nbReader.baustein(e) || {}; arten[k] = (arten[k] || 0) + 1;
        if (!gueltig.includes(k) || b.key !== k) f.push('Schlüssel ' + k + ' / ' + b.key);
        const allg = de ? B[k].de : B[k].en;
        if (!b.name || !b.name.startsWith(allg) || b.name.length > 120 || /\{|undefined|null/.test(b.name)) f.push(k + ': ' + b.name); }
      const ohne = el.filter(e => !e.getAttribute('data-baustein') && !e.closest('[data-vorschlag=nein]')).length;
      if (ohne) f.push(ohne + ' wählbare Elemente ohne data-baustein');
      return {fehler: f.slice(0, 5), n: n, arten: arten, beispiel: el.slice(0, 40).map(e => __nbReader.baustein(e)).filter(Boolean).map(b => b.name).slice(0, 3)}; }'''
    GUELTIG = ['nb-titel', 'nb-kapitel', 'nb-absatz', 'nb-abbildung', 'nb-uebung', 'nb-code', 'nb-formel', 'nb-gliederung']
    v7f, v7n, v7arten, beisp = [], 0, {}, []
    for lang in ('de', 'en'):
        c7, p7, f7 = rahmen(br, 'eltern.html' if lang == 'de' else 'eltern-en.html', {'width': 1400, 'height': 900})
        p7.evaluate('() => an(true)'); p7.wait_for_timeout(300)
        for seite in ('einf', 'k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'fazit', 'quellen'):
            f7.evaluate("(s) => { const r = window.__nbReader; r.geh(s); }", seite); p7.wait_for_timeout(250)
            p7.evaluate('() => stift()'); p7.wait_for_timeout(250)
            r7 = f7.evaluate(V7, GUELTIG); v7n += r7['n']
            for k, x in r7['arten'].items(): v7arten[k] = v7arten.get(k, 0) + x
            v7f += ['%s/%s: %s' % (lang, seite, x) for x in r7['fehler']]
            if seite in ('k2', 'einf') and lang == 'de': beisp += r7.get('beispiel', [])
            p7.keyboard.press('Escape'); p7.wait_for_timeout(150)      # die Tastatur liegt nach dem Stift im Leser (Hinweis)
            if f7.evaluate(AKTIV): v7f.append('%s/%s: Esc beendet die Auswahl nicht' % (lang, seite))
        c7.close()
    v7 = v7n > 0 and not v7f and set(v7arten) == set(GUELTIG) and EL5.get('baustein') in GUELTIG and bool(EL5.get('name'))
    row('V7', v7, 'Elemente mit Baustein %d (je Art %s), Fehler %d %s, V5: baustein %r, name %r, Beispiele %s'
        % (v7n, v7arten, len(v7f), v7f[:3], EL5.get('baustein'), EL5.get('name'), beisp[:4]))
    c.close()
    c, pg, f = rahmen(br, 'eltern-handy.html', {'width': 390, 'height': 844})
    pg.evaluate('() => an(true)'); pg.wait_for_timeout(400)
    handy = f.evaluate(SICHTBAR); c.close()
    row('V3', kopf == 0 and handy == 0, 'eigene Knöpfe „Vorschlag machen“ mit Konto in der App: Kopf (1366) %d, Handy (390) %d' % (kopf, handy))
    row('V6', allein == 0, 'allein (Download, ohne App): Knöpfe %d' % allein)
    br.close()
srv.shutdown()
print('Seitenfehler:', len(err), err[:3])
if err: fails.append('Seitenfehler')
print('EIN VORSCHLAGSWEG OK' if not fails else 'FAILURES: ' + ', '.join(fails))
sys.exit(1 if fails else 0)
