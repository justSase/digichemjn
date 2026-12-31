r"""Stufe 3 (28.11.2026, Werkstatt N) — LESER v1.89: TAFEL, DOPPELSEITE, FALSCH ÖFFNET NICHTS, RING, VORSCHLAG MACHEN.
Je Zeile eine Eigenschaft, gemessen im echten Browser an lesen.html aus dist/ (Playwright).
    python3 tests/regress/r_leser_v189.py [--dist dist] [--port 20941] [--nur ABCDE] [--bilder ordner]

  A1  Complex und Sets: jede Abbildung mit Reglern zeichnet der Browser (Tafel) — 14 von 14 (7 + 7), ohne Python
  A2  Tafel = Python-Bild: je Abbildung die Startwerte und zwei Stufen des Baus (data-z) — Anteil abweichender Bildpunkte ≤ 5 % (hell; Texte mitten statt nach DejaVu-Maßen: Pascal-Dreieck 3,7 %)
  A3  Ziehen (Complex 2.1, Punkt z): 24 Schritte mit der Maus — der Wert folgt sofort (im selben Bild), läuft nur in eine Richtung
      (springt nicht hin und her), jeder Schritt < 16 ms Zeichnen; Regler und Kopfwert zeigen am Ende denselben Wert wie der Punkt
  A4  Ziehen in jeder Abbildung mit Griff (Complex 1–7, Sets 2, 3, 6, 7): der erste Griff bewegt sich, der Wert ändert sich, < 16 ms
  A5  Handy (iPhone 13): Tafel zeichnet auch in der Handy-Fassung, kleinste Schrift der Tafel ≥ 12 px
  B1  (seit Runde 4 ohne Doppelseite, T Paket 4) bei 2400 und 1920 px rollt nichts quer
  C1  Falsche Antwort (Complex, Übung 1, im Leser getippt): Kapitel 2 bleibt zu; richtige Antwort: Kapitel 2 offen
  D1  Gliederung: jedes Kapitel hat einen Ring; nach Übung 1 gelöst (Rechnen + Programmieren an) ist Kapitel 1 zur Hälfte gefüllt
  E1  Vorschlag ohne Konto: kein Knopf (Leser allein und im Rahmen ohne Meldung der App)
  E2  Vorschlag mit Konto ({digiVorschlagAn: true}; Runde 5: kein eigener Knopf, der Stift der App schickt {digiVorschlagStart}): Hover hebt einen Absatz hervor, Klick öffnet das Textfeld, Senden
      gibt {digiVorschlag: {bereich, text, element: {ort, selektor, text, bild}}} an die App: ort ohne ? und #, alle Felder ≤ Grenzen,
      bild = PNG (data:image/png;base64, Kennung \\x89PNG) ≤ 300 KB
Gegenprobe: gegen v1.88 (Hülle 2026-11-24a) rot in A1–A5, B1, C1, D1, E2 (E1 grün: dort gibt es keinen Knopf). exit 0 = LESER v1.89 OK."""
import sys, os, json, statistics, time, re, threading, functools, http.server, socketserver, tempfile, base64, io
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); PA = int(opt('--port', '20941')); NUR = opt('--nur', 'ABCDE')
BILDER = opt('--bilder')
from playwright.sync_api import sync_playwright
try:
    from PIL import Image, ImageChops
except Exception:
    Image = None
rows, fails = [], []
def row(n, ok, det):
    rows.append((n, ok, det)); print('%-4s %s  %s' % (n, 'ok ' if ok else 'RED', det), flush=True)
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
tmp = tempfile.mkdtemp(prefix='rl189_')
for x in ('huelle', 'inhalt'): os.symlink(os.path.join(DIST, x), os.path.join(tmp, x))
# die App als Stand-in: hält den Leser im Rahmen, sammelt seine Nachrichten, meldet auf Wunsch ein Konto
ELTERN = """<!doctype html><meta charset=utf-8><body style="margin:0;background:#111"><script>
window.got = []; addEventListener('message', function (e) { if (e.data && typeof e.data === 'object') got.push(e.data); });
function konto(an) { document.getElementById('f').contentWindow.postMessage({digiVorschlagAn: an}, location.origin); }
function stift() { document.getElementById('f').contentWindow.postMessage({digiVorschlagStart: true}, location.origin); }
</script><iframe id=f src="%s" style="width:1366px;height:860px;border:0"></iframe>"""
open(os.path.join(tmp, 'eltern.html'), 'w').write(ELTERN % pfad('complex-numbers'))
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PA), functools.partial(Q, directory=tmp)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
def url(nb, lang='de'): return 'http://127.0.0.1:%d%s' % (PA, pfad(nb, lang))
def bereit(pg): pg.wait_for_selector('.l-app[data-bereit]', state='attached', timeout=60000); pg.wait_for_timeout(500)
def setze(pg, kv):
    pg.evaluate("(kv) => { const K = 'digichemjn.' + __nbReader.id + '.reader.'; for (const k in kv) { if (kv[k] === null) localStorage.removeItem(K + k); else localStorage.setItem(K + k, kv[k]); } }", kv)
def alle_frei(pg):
    tk = pg.evaluate("() => __nbReader.tasks()")
    setze(pg, {('code.' if t['kind'] == 'code' else 'task.') + t['key']: 'skipped' for t in tk}); pg.reload(); bereit(pg)
FIGS = "() => [...document.querySelectorAll('.l-seite:not([hidden]) figure.l-abb')].filter(f => f.querySelector('.nbrw-slider[data-tafel]')).map(f => f.id)"
# ein Python-Bild des Baus (data-z, Bild fi) an die Stelle der Tafel legen (wie zeigeFrame), Werte der Stufe zurückgeben
PYBILD = r"""async ([fid, q, j]) => {
  const f = document.getElementById(fid), sl = f.querySelector('.nbrw-slider[data-tafel]'), b64 = sl.getAttribute('data-z');
  const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  const P = JSON.parse(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).text());
  const fi = q < 0 ? 0 : P.c[q].i[j], lab = q < 0 ? null : P.c[q].l[j];
  const t = document.createElement('template'); t.innerHTML = P.f[fi].replace(/(\sid=["'])/g, '$1cmp-').replace(/url\(#/g, 'url(#cmp-').replace(/(href=["'])#/g, '$1#cmp-'); const svg = t.content.querySelector('svg');
  svg.removeAttribute('width'); svg.removeAttribute('height'); svg.removeAttribute('style'); svg.setAttribute('class', (svg.getAttribute('class') || '') + ' l-plot');
  const bilder = f.querySelectorAll('.l-abb-bild'), bild = bilder[bilder.length - 1], alt = bild.querySelector('svg'); alt.style.display = 'none'; alt.setAttribute('data-weg', '1');
  bild.appendChild(svg); svg.setAttribute('data-py', '1');
  const vb = alt.getAttribute('viewBox'); if (vb) svg.setAttribute('viewBox', vb);
  return {lab: lab, n: q < 0 ? 0 : P.c[q].l.length, d: q < 0 ? 0 : P.c[q].d};
}"""
PYWEG = """(fid) => { const f = document.getElementById(fid); f.querySelectorAll('svg[data-py]').forEach(s => s.remove()); f.querySelectorAll('svg[data-weg]').forEach(s => { s.style.display = ''; s.removeAttribute('data-weg'); }); }"""
def zahl(s):
    s = str(s).replace('−', '-').replace(',', '.')
    try: return float(s)
    except ValueError: return s
def bild(el):
    return Image.open(io.BytesIO(el.screenshot())).convert('RGB')
def abweichung(a, b):
    if a.size != b.size:          # ein Bild 1–2 px höher (Rundung des Rahmens): auf das gemeinsame Maß schneiden
        if abs(a.size[0] - b.size[0]) > 3 or abs(a.size[1] - b.size[1]) > 3: return 1.0
        w, h = min(a.size[0], b.size[0]), min(a.size[1], b.size[1]); a, b = a.crop((0, 0, w, h)), b.crop((0, 0, w, h))
    d = ImageChops.difference(a, b).convert('L').point(lambda x: 255 if x > 48 else 0)
    return sum(1 for p in d.get_flattened_data() if p) / float(a.size[0] * a.size[1])
err = []
with sync_playwright() as P:
    br = P.chromium.launch()
    def ctx(handy=False, w=1366, h=900, thema='dark'):
        kw = dict(P.devices['iPhone 13']) if handy else {'viewport': {'width': w, 'height': h}}
        c = br.new_context(color_scheme=thema, **kw); c.add_init_script("try{localStorage.setItem('digi.thema','%s')}catch(e){}" % thema)
        pg = c.new_page(); pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('console', lambda m: err.append('console: ' + m.text[:160]) if m.type == 'error' else None)
        return c, pg
    if 'A' in NUR:
        tafeln, vergl, zieh = {}, [], []
        for nb in ('complex-numbers', 'sets'):
            # hell: dort ist das Python-Bild maßgeblich (dunkel malte Python weiße Masken in die Venn-Bilder, die Tafel Löcher)
            c, pg = ctx(thema='hell' and 'light'); pg.goto(url(nb, 'en')); bereit(pg); alle_frei(pg)
            n = pg.evaluate("() => document.querySelectorAll('.l-seite[data-seite^=k]').length")
            for k in range(1, n + 1):
                pg.evaluate("(k) => __nbReader.geh('k' + k, 'abbildung')", k); pg.wait_for_timeout(250)
                for fid in pg.evaluate(FIGS):
                    T = pg.evaluate("(f) => __nbReader.tafel ? __nbReader.tafel(f) : null", fid)
                    tafeln[fid] = T
                    if not T or Image is None: continue
                    fig = pg.query_selector('#' + fid); fig.scroll_into_view_if_needed(); pg.wait_for_timeout(120)
                    # Startwerte, dann zwei Stufen des ersten und des letzten Reglers
                    stufen = [(-1, 0)]
                    info = pg.evaluate("(f) => { const sl = document.getElementById(f).querySelector('.nbrw-slider[data-tafel]'); return !!sl.getAttribute('data-z'); }", fid)
                    nq = len(T['v'])
                    for q in sorted({0, max(0, nq - 1)}):
                        stufen += [(q, 0), (q, -1)]
                    for q, j in stufen:
                        el = fig.query_selector_all('.l-abb-bild')[-1]
                        try:
                            meta = pg.evaluate(PYBILD, [fid, q, j if j >= 0 else 0]) if q < 0 else None
                            if q >= 0:
                                pg.evaluate(PYWEG, fid)
                                m0 = pg.evaluate("async ([fid, q]) => { const f = document.getElementById(fid), sl = f.querySelector('.nbrw-slider[data-tafel]'); const bin = atob(sl.getAttribute('data-z')), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); const P = JSON.parse(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).text()); return P.c[q] ? P.c[q].l.length : 0; }", [fid, q])
                                if not m0: continue
                                jj = j if j >= 0 else m0 - 1
                                meta = pg.evaluate(PYBILD, [fid, q, jj])
                            py = bild(el); pg.evaluate(PYWEG, fid)
                            if q >= 0:
                                name = [s for s in pg.evaluate("(f) => [...document.getElementById(f).querySelectorAll('.l-rz[data-name]')].map(z => z.getAttribute('data-name'))", fid)][q]
                                v = dict(T['v']); v[name] = zahl(meta['lab'])
                                if isinstance(v[name], str) and v[name].isdigit(): v[name] = int(v[name])
                                pg.evaluate("([f, v]) => __nbReader.tafelSetze(f, v)", [fid, v]); pg.wait_for_timeout(60)
                            js = bild(el)
                            dv = abweichung(py, js); vergl.append((fid, q, j, dv))
                            if BILDER and dv > 0.004:
                                os.makedirs(BILDER, exist_ok=True); w0 = py.size[0]
                                cc = Image.new('RGB', (w0 * 2, py.size[1])); cc.paste(py, (0, 0)); cc.paste(js, (w0, 0)); cc.save(os.path.join(BILDER, 'vergleich-%s-%d-%d.png' % (fid[-18:], q, j)))
                        finally:
                            pg.evaluate(PYWEG, fid)
                            pg.evaluate("([f, v]) => __nbReader.tafelSetze(f, v)", [fid, T['v']])
                    # Ziehen am ersten Griff: 12 Schritte nach rechts oben
                    pg.evaluate("(f) => { const b = document.getElementById(f).querySelectorAll('.l-abb-bild'); b[b.length - 1].scrollIntoView({block: 'center'}); }", fid); pg.wait_for_timeout(150)
                    T = pg.evaluate("(f) => __nbReader.tafel(f)", fid)
                    if T and T['griffe'] and T['griffe'][0]:
                        # five drags; per step the median of the five times, so a busy machine does not turn A4 red,
                        # but a step that is slow every time still does (limit unchanged: 16 ms)
                        g = T['griffe'][0]; v0 = dict(T['v']); runs, moved = [], []
                        for _ in range(5):
                            ms = []
                            pg.mouse.move(g['x'], g['y']); pg.mouse.down()
                            for s in range(1, 13):
                                pg.mouse.move(g['x'] + 4 * s, g['y'] - 3 * s); pg.wait_for_timeout(20)
                                ms.append(pg.evaluate("(f) => __nbReader.tafel(f).ms", fid))
                            pg.mouse.up(); v1 = pg.evaluate("(f) => __nbReader.tafel(f).v", fid)
                            runs.append(ms); moved.append(v0 != v1)
                            pg.evaluate("([f, v]) => __nbReader.tafelSetze(f, v)", [fid, v0])
                        zieh.append((fid, T['plan'], all(moved), max(statistics.median(x) for x in zip(*runs)), max(map(max, runs))))
            c.close()
        nt = sum(1 for t in tafeln.values() if t)
        row('A1', nt == 15 and len(tafeln) == 15, '%d von %d Abbildungen mit Reglern zeichnet der Browser: %s' % (nt, len(tafeln), ' '.join(sorted(t['plan'] for t in tafeln.values() if t))))
        schlecht = [x for x in vergl if x[3] > 0.05]
        row('A2', bool(vergl) and not schlecht, '%d Vergleiche Tafel/Python, größte Abweichung %.2f %% (%s), über 5 %%: %d %s'
            % (len(vergl), 100 * max([x[3] for x in vergl] or [1]), (max(vergl, key=lambda x: x[3])[0][-14:] if vergl else '-'), len(schlecht), [(x[0][-10:], x[1], x[2], round(100 * x[3], 1)) for x in schlecht[:4]]))
        zg = [z for z in zieh if z[2] and z[3] < 16]
        row('A4', len(zieh) >= 11 and len(zg) == len(zieh), '%d Abbildungen mit Griff, bewegt und < 16 ms: %d · langsamster Schritt %.2f ms (Median aus 5, Einzelwert bis %.2f) · %s'
            % (len(zieh), len(zg), max([z[3] for z in zieh] or [0]), max([z[4] for z in zieh] or [0]), ' '.join('%s%s' % (z[1], '' if z in zg else '(RED)') for z in zieh)))
        # A3 — der gemeldete Fall: Complex 2.1, Punkt z ziehen
        c, pg = ctx(); pg.goto(url('complex-numbers', 'de')); bereit(pg); alle_frei(pg)
        pg.evaluate("() => __nbReader.geh('k2', 'abbildung')"); pg.wait_for_timeout(400)
        fid = pg.evaluate(FIGS)[0]; pg.query_selector('#' + fid).scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        T = pg.evaluate("(f) => __nbReader.tafel ? __nbReader.tafel(f) : null", fid)
        seq, ms, sofort = [], [], 0
        if T and T['griffe']:
            # five equal drags; the time per step is the median of the five (see A4)
            g = T['griffe'][0]; seqs, runs = [], []
            for run in range(5):
                if run: pg.evaluate("([f, v]) => __nbReader.tafelSetze(f, v)", [fid, T['v']]); pg.wait_for_timeout(60)
                seq, one = [], []
                pg.mouse.move(g['x'], g['y']); pg.mouse.down()
                for s in range(1, 25):
                    pg.mouse.move(g['x'] + 5 * s, g['y'] + 2 * s)
                    v = pg.evaluate("(f) => new Promise(r => requestAnimationFrame(() => r(__nbReader.tafel(f))))", fid)
                    kopf = pg.evaluate("(f) => document.getElementById(f).querySelector('.l-ablesen .l-zahl b').textContent", fid)
                    seq.append((v['v']['a'], v['v']['b'], kopf)); one.append(v['ms'])
                pg.mouse.up()
                seqs.append(seq); runs.append(one)
            ms = [statistics.median(x) for x in zip(*runs)]
            ende = pg.evaluate("(f) => ({v: __nbReader.tafel(f).v, r: [...document.getElementById(f).querySelectorAll('input.l-range')].map(r => +r.value), k: document.getElementById(f).querySelector('.l-ablesen .l-zahl b').textContent})", fid)
            def kz(a, b): return ('%.3f' % (a * a + b * b) ** .5).replace('.', ',')      # the first number is |z| (28.12.2026)
            sofort = min(sum(1 for a, b, k in seq if k == kz(a, b)) for seq in seqs)
            mono = all(q[i + 1][0] >= q[i][0] and q[i + 1][1] <= q[i][1] for q in seqs for i in range(len(q) - 1))
            gleich = abs(ende['r'][0] - ende['v']['a']) < 1e-9 and abs(ende['r'][1] - ende['v']['b']) < 1e-9
            row('A3', mono and sofort == len(seq) and max(ms) < 16 and gleich and seq[-1][0] > seq[0][0],
                '24 Schritte: a %.1f → %.1f, b %.1f → %.1f · nur eine Richtung: %s · Kopfwert sofort richtig: %d/24 · Zeichnen max %.2f ms (Median aus 5) · Regler = Punkt: %s (%s)'
                % (seq[0][0], seq[-1][0], seq[0][1], seq[-1][1], mono, sofort, max(ms), gleich, ende['k']))
        else:
            row('A3', False, 'BAD: keine Tafel in Abbildung 2.1')
        c.close()
        # A5 Handy
        c, pg = ctx(handy=True); pg.goto(url('complex-numbers', 'de')); bereit(pg); alle_frei(pg)
        res = []
        for k in (2, 5):
            pg.evaluate("(k) => __nbReader.geh('k' + k, 'abbildung')", k); pg.wait_for_timeout(500)
            fid = pg.evaluate(FIGS)[0]; pg.query_selector('#' + fid).scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            r = pg.evaluate("(f) => { const s = document.getElementById(f).querySelector('.l-abb-bild svg'); const ts = [...s.querySelectorAll('.nbt-ebene text')].filter(t => t.getClientRects().length && (t.textContent || '').trim()); const fs = ts.map(t => { const m = t.getScreenCTM(); return parseFloat(getComputedStyle(t).fontSize) * Math.hypot(m.a, m.b); }); return {handy: s.hasAttribute('data-handy'), tafel: !!document.getElementById(f).getAttribute('data-tafel'), n: ts.length, min: fs.length ? Math.min(...fs) : 99}; }", fid)
            res.append((k, r))
        c.close()
        row('A5', all(r['tafel'] for k, r in res) and all(r['min'] >= 12 for k, r in res),
            ' · '.join('Abb. %d.1: Tafel %s, Handy-Fassung %s, %d Texte, kleinste %.1f px' % (k, r['tafel'], r['handy'], r['n'], r['min']) for k, r in res))
    if 'B' in NUR:
        out = {}
        for w in (2400, 1920):
            c, pg = ctx(w=w, h=1300); pg.goto(url('complex-numbers', 'de')); bereit(pg); alle_frei(pg)
            pg.evaluate("() => __nbReader.geh('k2')"); pg.wait_for_timeout(600)
            out[w] = pg.evaluate("""() => { const s = document.querySelector('.l-seite:not([hidden])'), t = s.querySelector('.l-text');
              const ps = [...t.querySelectorAll('p.l-lt')].filter(p => p.getClientRects().length), xs = [...new Set(ps.map(p => Math.round(p.getBoundingClientRect().left)))];
              const f = t.querySelector('figure.l-abb'), fr = f ? f.getBoundingClientRect() : null, tr = t.getBoundingClientRect();
              return {spalten: getComputedStyle(t).columnCount, links: xs.sort((a, b) => a - b), breite: Math.round(tr.width),
                      abb: fr ? Math.round(fr.left - tr.left) + '…' + Math.round(fr.right - tr.left) : null, quer: document.documentElement.scrollWidth > innerWidth}; }""")
            if BILDER: os.makedirs(BILDER, exist_ok=True); pg.screenshot(path=os.path.join(BILDER, 'doppelseite-%d.png' % w))
            c.close()
        a, b = out[2400], out[1920]
        # 27.12.2026 (T Paket 4): B1 entfällt. Die Doppelseite (reader-layouts.css, ab 2200 px columns:2) setzt seit Runde 4
        # reader-fit.css außer Kraft (.l-text{display:grid!important;columns:auto!important}); der Leser hat eine Spalte.
        # Gemessen wird nur noch, dass nichts quer rollt.
        row('B1', not a['quer'] and not b['quer'], 'Doppelseite entfällt (Runde 4) · quer rollt: 2400 %s, 1920 %s' % (a['quer'], b['quer']))
    if 'C' in NUR:
        c, pg = ctx(); pg.goto(url('complex-numbers', 'de')); bereit(pg)
        setze(pg, {'task.t1': None, 'code.t1': None}); pg.reload(); bereit(pg)
        pg.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(500)
        karte = pg.query_selector('.l-seite:not([hidden]) .nbrw-task[data-task=t1]')
        a = pg.evaluate("() => { const t = document.querySelector('.l-seite:not([hidden]) .nbrw-task[data-task=t1]'); return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(t.getAttribute('data-a')), c => c.charCodeAt(0)))); }")
        felder = karte.query_selector_all('input.nbrw-input')
        def tippe(werte):
            for f, x in zip(felder, werte): f.fill(x)
            karte.query_selector('.nbrw-check').click(); pg.wait_for_timeout(400)
        falsch = [str(round(x[1] + 7.5, 3)).replace('.', ',') for x in a['f']]
        tippe(falsch)
        st1 = pg.evaluate("() => ({k2: __nbReader.kapOffen(1), st: localStorage.getItem('digichemjn.' + __nbReader.id + '.reader.task.t1'), toc: !!document.querySelector('.l-inhalt .l-toc li:nth-child(3) .l-gesperrt')})")
        richtig = [str(x[1]).replace('.', ',') for x in a['f']]
        tippe(richtig)
        st2 = pg.evaluate("() => ({k2: __nbReader.kapOffen(1), st: localStorage.getItem('digichemjn.' + __nbReader.id + '.reader.task.t1')})")
        if BILDER: pg.screenshot(path=os.path.join(BILDER, 'falsch-richtig.png'))
        c.close()
        row('C1', st1['st'] == 'wrong' and st1['k2'] is False and st2['st'] == 'solved' and st2['k2'] is True,
            'falsch (%s): Stand %s, Kapitel 2 offen: %s · richtig (%s): Stand %s, Kapitel 2 offen: %s' % ('; '.join(falsch), st1['st'], st1['k2'], '; '.join(richtig), st2['st'], st2['k2']))
    if 'D' in NUR:
        c, pg = ctx(w=1920, h=1080); pg.goto(url('complex-numbers', 'de')); bereit(pg)
        setze(pg, {'task.t1': 'solved', 'code.t1': None, 'rechnen': '1', 'code': '1'}); pg.reload(); bereit(pg)
        r = pg.evaluate("""() => { const lis = [...document.querySelectorAll('.l-inhalt .l-toc > li')].filter(li => /^k\\d/.test((li.querySelector('.l-toc-a') || {}).getAttribute ? '' : ''));
          const nr = [...document.querySelectorAll('.l-inhalt .l-toc .l-nr')];
          const ringe = nr.filter(n => n.classList.contains('l-ring') || n.classList.contains('l-gesperrt'));
          const k1 = document.querySelector('.l-inhalt .l-toc .l-ring[data-anteil]');
          return {n: nr.length, ringe: nr.filter(n => n.classList.contains('l-ring')).length, zu: nr.filter(n => n.classList.contains('l-gesperrt')).length,
                  anteil: [...document.querySelectorAll('.l-inhalt .l-ring[data-anteil]')].map(x => +x.getAttribute('data-anteil')),
                  bogen: !!document.querySelector('.l-inhalt .l-ring .l-ring-f')}; }""")
        if BILDER:
            el = pg.query_selector('.l-inhalt'); el.screenshot(path=os.path.join(BILDER, 'gliederung-ring.png'))
        c.close()
        row('D1', r['ringe'] >= 1 and r['ringe'] + r['zu'] >= 7 and 50 in r['anteil'] and r['bogen'],
            '%d Kapitel-Marken: %d Ringe, %d zu · Anteile %s · Bogen gezeichnet: %s' % (r['n'], r['ringe'], r['zu'], r['anteil'], r['bogen']))
    if 'E' in NUR:
        c, pg = ctx(); pg.goto(url('complex-numbers', 'de')); bereit(pg)
        allein = pg.evaluate("() => [...document.querySelectorAll('.l-vorschlag')].filter(b => b.getClientRects().length).length"); c.close()
        c, pg = ctx(w=1400, h=900); pg.goto('http://127.0.0.1:%d/eltern.html' % PA)
        f = None
        for _ in range(150):
            f = pg.frames[1] if len(pg.frames) > 1 else None
            if f and f.query_selector('.l-app[data-bereit]'): break
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(600)
        ohne = f.evaluate("() => [...document.querySelectorAll('.l-vorschlag')].filter(b => b.getClientRects().length).length")
        row('E1', allein == 0 and ohne == 0, 'Knöpfe „Vorschlag machen“: Leser allein %d, im Rahmen ohne Konto %d' % (allein, ohne))
        pg.evaluate("() => konto(true)"); pg.wait_for_timeout(400)
        mit = f.evaluate("() => [...document.querySelectorAll('.l-vorschlag')].filter(b => b.getClientRects().length).length")
        f.evaluate("() => { __nbReader.geh('k1', 'text'); }"); pg.wait_for_timeout(500)
        # Runde 5 (29.11.2026): in der App kein eigener Knopf mehr — der Stift der App startet die Auswahl ({digiVorschlagStart})
        ok_e = False; det = 'BAD'
        if True:
            pg.evaluate("() => stift()"); pg.wait_for_timeout(300)
            p = f.query_selector('.l-seite:not([hidden]) p.l-lt'); p.scroll_into_view_if_needed(); bb = p.bounding_box()
            fr = pg.query_selector('#f').bounding_box()
            pg.mouse.move(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(200)
            hov = f.evaluate("() => !!document.querySelector('p.l-lt.l-wahl-hover')")
            if BILDER: pg.screenshot(path=os.path.join(BILDER, 'vorschlag-hover.png'))
            pg.mouse.click(fr['x'] + bb['x'] + 40, fr['y'] + bb['y'] + 10); pg.wait_for_timeout(300)
            panel = f.query_selector('.l-wahl-panel textarea')
            if panel:
                panel.fill('Der erste Satz ist zu lang. Bitte in zwei Sätze teilen.')
                if BILDER: pg.screenshot(path=os.path.join(BILDER, 'vorschlag-feld.png'))
                f.query_selector('.l-wahl-panel .l-haupt').click(); pg.wait_for_timeout(2500)
            got = [g['digiVorschlag'] for g in pg.evaluate('got') if 'digiVorschlag' in g]
            m = got[-1] if got else {}
            el = m.get('element') or {}
            bild_ok, kb = False, 0
            if el.get('bild', '').startswith('data:image/png;base64,'):
                raw = base64.b64decode(el['bild'].split(',', 1)[1]); kb = len(raw) / 1024.0; bild_ok = raw[:4] == b'\x89PNG' and len(raw) <= 307200
                if BILDER: open(os.path.join(BILDER, 'vorschlag-bild.png'), 'wb').write(raw)
            felder_ok = (set(el) <= {'ort', 'selektor', 'text', 'bild', 'baustein', 'name'} and all(isinstance(el.get(k), str) for k in ('ort', 'selektor', 'text'))
                         and len(el.get('ort', '')) <= 300 and len(el.get('selektor', '')) <= 300 and len(el.get('text', '')) <= 500
                         and not re.search(r'[?#<]', el.get('ort', '')) and '<' not in el.get('selektor', '') and '<' not in el.get('text', '') and el.get('text'))
            ok_e = mit == 0 and hov and bool(got) and m.get('bereich') == 'notebooks' and m.get('text', '').startswith('Der erste Satz') and felder_ok and bild_ok
            det = ('eigene Knöpfe mit Konto (Runde 5: 0): %d · Hover hebt Absatz hervor: %s · Nachrichten an die App: %d · ort %r · selektor %r · text %d Zeichen · bild PNG %s, %.0f KB'
                   % (mit, hov, len(got), el.get('ort'), (el.get('selektor') or '')[:60], len(el.get('text') or ''), bild_ok, kb))
        row('E2', ok_e, det)
        c.close()
    br.close()
print('Seitenfehler:', len(err), err[:3])
if err: fails.append('Seitenfehler')
print('LESER v1.89 OK' if not fails else 'FAILURES: ' + ', '.join(fails))
if opt('--json'):
    json.dump({'zeilen': [{'n': n, 'ok': ok, 'detail': d} for n, ok, d in rows], 'seitenfehler': err[:20]}, open(opt('--json'), 'w'), ensure_ascii=False, indent=1)
sys.exit(1 if fails else 0)
