"""R9 (24.11.2026, Werkstatt R9 „Stufe 2b“) — LESER: KAPITEL FERTIG WIE DIE APP, „GELESEN“ ZUR APP, ABBILDUNGEN AM HANDY, KOPFWERTE DEUTSCH.
Je Zeile eine Eigenschaft (lesen.html aus dist/).
    python3 tests/regress/r9_leser.py [--dist dist] [--ports 20930,20931] [--nur ABCD]

  A1  ML beim ersten Öffnen: „0 von 13“; Kapitel 1 bis zum Ende gelesen → „1 von 13“ (Desktop und iPhone 13)
  A2  Complex: eine FALSCHE Antwort macht Kapitel 1 nicht fertig (Sase: „gelöst“); gelöst + Programmieraufgabe gelöst → fertig
  A3  „Nur lesen“ (Rechnen und Programmieren aus): Kapitel 1 bis zum Ende gelesen → 1 fertig (vorher zählte nur lesen nie)
  B1  Im Rahmen der App: „gelesen“ geht als stand["lesen.k1"] = {status: "gelesen"} mit digiFortschritt hinaus (voll und als Änderung)
  B2  {digiFortschrittSetzen: lesen.k2 gelesen} (anderes Gerät) → Kapitel 2 im Leser gelesen (localStorage), Zählung 1 → 2; null → wieder offen
  C1  Abbildungen am Handy (iPhone 13): je Notebook kommen Handy-Fassungen (handy.<sprache>.json geladen, svg[data-handy]); am Desktop
      1366 keine Handy-Fassung und keine Handy-Datei (dort bleibt alles gleich)
  C2  Kleinste Beschriftung in den Abbildungen am iPhone 13 ≥ 12 px in allen sechs Notebooks, gemessen an der Glyphe im Bild: die
      Schriftgröße, mit der die Abbildung gezeichnet ist (data-l-fs bzw. font-size im SVG), × Maßstab des Bilds auf dem Bildschirm
      (Breite / viewBox des Baus). Dazu: 0 ausgeblendete Achsenzahlen. (Der Leser hob schon vorher jede Schrift auf 14,5 px an, dafür schrumpfte
      die Zeichnung auf 0,3–0,6 und jede zweite Achsenzahl fiel weg — dieser Notbehelf zählt hier nicht.)
  D1  Kopfwerte deutsch: kein Bindestrich-Minus vor einer Zahl, kein Dezimalpunkt in den Kopfwerten (Complex: alle Abbildungen mit Kopfwerten)
Gegenprobe: gegen den R7-Bau (v1.87, Hülle 2026-11-23a) rot in A2, A3, B1, B2, C1, C2, D1. exit 0 = R9-LESER OK."""
import sys, os, json, time, re, threading, functools, http.server, socketserver, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); PA, PB = [int(x) for x in opt('--ports', '20930,20931').split(',')]; NUR = opt('--nur', 'ABCD')
from playwright.sync_api import sync_playwright
rows, fails = [], []
def row(n, ok, det):
    rows.append(n); print('%-4s %s  %s' % (n, 'ok ' if ok else 'RED', det), flush=True)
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
tmp = tempfile.mkdtemp(prefix='r9l_')
for x in ('huelle', 'inhalt'): os.symlink(os.path.join(DIST, x), os.path.join(tmp, x))
ELTERN = """<!doctype html><meta charset=utf-8><body style="margin:0"><script>
window.got = []; addEventListener('message', function (e) { if (e.data && e.data.digiFortschritt) got.push(e.data.digiFortschritt); });
</script><iframe id=f src="%s" style="width:1366px;height:900px;border:0"></iframe>"""
open(os.path.join(tmp, 'eltern.html'), 'w').write(ELTERN % pfad('ml-llm-ai'))
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PA), functools.partial(Q, directory=tmp)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
def url(nb, lang='de'): return 'http://127.0.0.1:%d%s' % (PA, pfad(nb, lang))
FORT = "() => { const b = document.querySelector('.l-inhalt-fuss .l-fort b'), s = document.querySelector('.l-inhalt-fuss .l-fort span'); return b ? b.textContent + ' ' + (s ? s.textContent : '') : null; }"
def nf(pg):
    t = pg.evaluate(FORT) or ''; m = re.match(r'(\d+)', t); return (int(m.group(1)) if m else None), t
def bereit(pg): pg.wait_for_selector('.l-app[data-bereit]', state='attached', timeout=60000); pg.wait_for_timeout(700)
def offen(pg, nb): pg.goto(url(nb)); bereit(pg)
def setze(pg, kv):
    pg.evaluate("(kv) => { const K = 'digichemjn.' + __nbReader.id + '.reader.'; for (const k in kv) localStorage.setItem(K + k, kv[k]); }", kv)
def neu(pg): pg.reload(); bereit(pg)
def ans_ende(pg):
    pg.evaluate("() => { const e = [...document.querySelectorAll('.l-seite:not([hidden]) .l-ende')][0]; if (e) e.scrollIntoView({block: 'center'}); }"); pg.wait_for_timeout(800)
# Schriftgröße jedes sichtbaren SVG-Texts in den Abbildungen der offenen Seite, in Bildschirm-Pixeln (Schrift × Maßstab der Matrix)
NATUR = """() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-abb svg[data-hk], .l-seite:not([hidden]) .l-abb svg.l-plot')].filter(s => s.getClientRects().length).map(s => {
  const vb0 = (s.getAttribute('viewBox') || '').split(/\\s+/).map(Number); const w = s.getBoundingClientRect().width; const k = vb0.length === 4 && vb0[2] ? w / vb0[2] : 0;
  const ts = [...s.querySelectorAll('text')].filter(t => (t.textContent || '').trim());
  const fs = ts.map(t => { const a = t.getAttribute('data-l-fs'); const m = /font-size:\\s*([\\d.]+)px/.exec(t.getAttribute('style') || ''); return parseFloat(a || (m && m[1]) || '0') * k; }).filter(x => x > 0);
  return {min: fs.length ? Math.round(Math.min(...fs) * 10) / 10 : null, weg: ts.filter(t => t.style.display === 'none').length}; }).filter(x => x.min !== null)"""
GLYPH = """() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-abb svg text')].filter(t => t.getClientRects().length && getComputedStyle(t).display !== 'none'
  && (t.textContent || '').trim()).map(t => { const m = t.getScreenCTM(); const fs = parseFloat(getComputedStyle(t).fontSize); return m ? Math.round(fs * Math.hypot(m.a, m.b) * 10) / 10 : null; }).filter(x => x)"""
err = []
with sync_playwright() as P:
    b = P.chromium.launch()
    def ctx(handy=False, se=False):
        kw = dict(P.devices['iPhone SE' if se else 'iPhone 13']) if handy else {'viewport': {'width': 1366, 'height': 900}}
        c = b.new_context(**kw); c._req = []; c.on('request', lambda r: c._req.append(r.url))
        pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on('pageerror', lambda e: err.append(str(e))); return c, pg
    if 'A' in NUR:
        r1 = []
        for handy in (False, True):
            c, pg = ctx(handy); offen(pg, 'ml-llm-ai'); n0, t0 = nf(pg); ans_ende(pg); n1, t1 = nf(pg); r1.append((handy, n0, n1, t1)); c.close()
        row('A1', all(x[1] == 0 and x[2] == 1 for x in r1), '; '.join('%s: %s → „%s“' % ('Handy' if x[0] else 'Desktop', x[1], x[3]) for x in r1))
        c, pg = ctx(); offen(pg, 'complex-numbers'); setze(pg, {'task.t1': 'wrong'}); neu(pg); n2, t2 = nf(pg)
        setze(pg, {'task.t1': 'solved', 'code.t1': 'solved'}); neu(pg); n3, t3 = nf(pg); c.close()
        row('A2', n2 == 0 and n3 == 1, 'task.t1 falsch: „%s“ · task.t1 + code.t1 gelöst: „%s“' % (t2, t3))
        c, pg = ctx(); offen(pg, 'complex-numbers'); setze(pg, {'rechnen': '0', 'code': '0'}); neu(pg); n4, t4 = nf(pg); ans_ende(pg); n5, t5 = nf(pg); c.close()
        row('A3', n4 == 0 and n5 == 1, 'nur lesen: erstes Öffnen „%s“ · Kapitel 1 gelesen: „%s“' % (t4, t5))
    if 'B' in NUR:
        c, pg = ctx(); pg.goto('http://127.0.0.1:%d/eltern.html' % PA)
        f = None
        for _ in range(150):
            f = pg.frames[1] if len(pg.frames) > 1 else None
            if f and f.query_selector('.l-app[data-bereit]'): break
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(900)
        f.evaluate("() => { const e = [...document.querySelectorAll('.l-seite:not([hidden]) .l-ende')][0]; if (e) e.scrollIntoView({block: 'center'}); }"); pg.wait_for_timeout(1500)
        got = pg.evaluate('got'); geles = [g for g in got if (g.get('stand') or {}).get('lesen.k1')]
        it = geles[-1]['stand']['lesen.k1'] if geles else {}
        row('B1', bool(geles) and it.get('stand') == {'status': 'gelesen'} and isinstance(it.get('geaendert'), (int, float)) and it['geaendert'] > 0,
            '%d Meldungen, mit lesen.k1: %d · %s' % (len(got), len(geles), json.dumps(it)[:120]))
        f.evaluate("() => location.reload()"); pg.wait_for_timeout(500)
        for _ in range(150):
            f = pg.frames[1]
            try:
                if f.query_selector('.l-app[data-bereit]'): break
            except Exception: pass
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(900); nv = nf(f)
        t = int(time.time() * 1000) + 1000
        pg.evaluate("(t) => document.getElementById('f').contentWindow.postMessage({digiFortschrittSetzen: {nb: 'ml-llm-ai', stand: {'lesen.k2': {stand: {status: 'gelesen'}, geaendert: t}}}}, location.origin)", t)
        pg.wait_for_timeout(900); k2 = f.evaluate("() => localStorage.getItem('digichemjn.ml-llm-ai.reader.gelesen.k2')"); nn = nf(f)
        pg.evaluate("(t) => document.getElementById('f').contentWindow.postMessage({digiFortschrittSetzen: {nb: 'ml-llm-ai', stand: {'lesen.k2': {stand: null, geaendert: t + 5}}}}, location.origin)", t)
        pg.wait_for_timeout(900); k2b = f.evaluate("() => localStorage.getItem('digichemjn.ml-llm-ai.reader.gelesen.k2')"); nz = nf(f); c.close()
        row('B2', nv[0] == 1 and k2 == '1' and nn[0] == 2 and k2b is None and nz[0] == 1, 'vorher „%s“ · lesen.k2 gesetzt: %s, „%s“ · null: %s, „%s“' % (nv[1], k2, nn[1], k2b, nz[1]))
    alle = ['vorlage', 'complex-numbers', 'intro-modeling', 'sets', 'start-here', 'ml-llm-ai']
    if 'C' in NUR:
        def alle_offen(pg):
            tk = pg.evaluate("() => __nbReader.tasks()")
            setze(pg, {('code.' if t['kind'] == 'code' else 'task.') + t['key']: 'skipped' for t in tk}); neu(pg)
        def messen(pg):
            n = pg.evaluate("() => document.querySelectorAll('.l-seite[data-seite^=k]').length"); px, hk, hh = [], 0, 0; weg = [0]
            for k in range(1, n + 1):
                pg.evaluate("(k) => __nbReader.geh('k' + k, 'abbildung')", k); pg.wait_for_timeout(250)
                pg.evaluate("() => document.querySelectorAll('.l-seite:not([hidden]) .l-abb').forEach(f => f.scrollIntoView())"); pg.wait_for_timeout(150)
                px += [x['min'] for x in pg.evaluate(NATUR)]; weg[0] += sum(x['weg'] for x in pg.evaluate(NATUR))
                hk += pg.evaluate("() => document.querySelectorAll('.l-seite:not([hidden]) .l-abb svg[data-hk]').length")
                hh += pg.evaluate("() => document.querySelectorAll('.l-seite:not([hidden]) .l-abb svg[data-handy]').length")
            return px, hk, hh, weg[0]
        c1, c2 = {}, {}
        for nb in alle:
            c, pg = ctx(True); offen(pg, nb); alle_offen(pg); px, hk, hh, wg = messen(pg)
            hd = [u for u in c._req if '/handy.' in u]; c.close()
            cd, pd = ctx(); offen(pd, nb); alle_offen(pd); pxd, hkd, hhd, _ = messen(pd); hdd = [u for u in cd._req if '/handy.' in u]; cd.close()
            c1[nb] = (hk, hh, len(hd), hhd, len(hdd)); c2[nb] = (min(px) if px else None, len(px), min(pxd) if pxd else None, wg)
            print('     %-16s Handy: %d Abbildungen, %d Handy-Fassung, Datei %d · kleinste Glyphe %s px (%d Abbildungen), ausgeblendete Achsenzahlen %d · Desktop: Handy-Fassung %d, Datei %d, kleinste %s px'
                  % (nb, hk, hh, len(hd), c2[nb][0], len(px), wg, hhd, len(hdd), c2[nb][2]), flush=True)
        row('C1', all(v[1] > 0 and v[2] >= 1 and v[3] == 0 and v[4] == 0 for v in c1.values()),
            ' · '.join('%s %d/%d' % (k[:7], v[1], v[0]) for k, v in c1.items()))
        row('C2', all(v[0] is not None and v[0] >= 12 and v[3] == 0 for v in c2.values()), ' · '.join('%s %s px/%d weg' % (k[:7], v[0], v[3]) for k, v in c2.items()))
    if 'D' in NUR:
        c, pg = ctx(); offen(pg, 'complex-numbers'); tk = pg.evaluate("() => __nbReader.tasks()")
        setze(pg, {('code.' if t['kind'] == 'code' else 'task.') + t['key']: 'skipped' for t in tk}); neu(pg)
        n = pg.evaluate("() => document.querySelectorAll('.l-seite[data-seite^=k]').length"); werte = []
        for k in range(1, n + 1):
            pg.evaluate("(k) => __nbReader.geh('k' + k, 'abbildung')", k); pg.wait_for_timeout(300)
            werte += pg.evaluate("() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-ablesen .l-zahl')].map(d => [d.querySelector('span').textContent, d.querySelector('b').textContent])")
        c.close()
        bs = [w for w in werte if re.search(r'(?<![A-Za-z])-(?=\s?\d)', w[1]) or re.search(r'\d\.\d', w[1])]
        en = [w for w in werte if re.fullmatch(r'(quadrant|real|imag|moduli|angles|result|product)', w[0].strip())]
        row('D1', werte and not bs and not en, '%d Kopfwerte · Bindestrich/Punkt: %s · englisch: %s' % (len(werte), bs[:4], en[:4]))
    b.close()
print('Seitenfehler:', len(err), err[:3])
if err: fails.append('Seitenfehler')
print('R9-LESER OK' if not fails else 'FAILURES: ' + ', '.join(fails))
sys.exit(1 if fails else 0)
