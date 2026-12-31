"""R7 (23.11.2026, Werkstatt R7 „Gesamtpaket Stufe 2“) — DREI LESER-KORREKTUREN, je Zeile eine Eigenschaft (lesen.html aus dist/).
    python3 tests/regress/r7_leser.py [--dist dist] [--ports 20730] [--nur A|B|C]

  A1  ML beim ersten Öffnen: „0 von 13 Kapiteln fertig“ (Desktop 1366 und iPhone 13) — ML hat keine Rechenaufgabe
  A2  ML: Kapitel 1 bis zum Ende gescrollt → Kapitel 1 fertig (1 von 13), auch nach Neuladen
  A3  ML: von Kapitel 1 zum nächsten Kapitel weitergeblättert (Taste →, Ende nie im Bild) → Kapitel 1 fertig
  A4  ML: Programmieraufgaben zählen mit — code.t1 gelöst → sein Kapitel fertig, ohne gelesen; ein Kapitel mit offener
      Programmieraufgabe bleibt offen, auch wenn bis zum Ende gelesen
  A5  Complex: beim ersten Öffnen 0 fertig; R9 (24.11., Sase Punkt 9): Kapitel 1 ist fertig, wenn ALLE seine Aufgaben der Einstellung
      gelöst sind (Rechnen und Programmieren an: task.t1 UND code.t1) — (behauptete bisher, R7: task.t1 allein genügt)
  B1  ML deutsch: keine englischen Reste im sichtbaren Lesetext (Tabellen Kapitel 1 und 13, Regler-Namen ohne Formel),
      ohne Code, Formeln, Quellen und Modell-Beispielsätze
  C1  Glossar am Handy (390 und 320 px, alle sechs Notebooks, alle Kapitel offen, Schriftstufe 2 und 4): zwei Glossar-Wörter
      überlappen mit ihren Tippflächen höchstens 1 px; die Lage aller Absätze ist mit und ohne Tippflächen gleich (kein Springen)
Gegenprobe: gegen den R5-Bau (Hülle 2026-11-22b) rot in A1–A4, B1, C1. exit 0 = R7-LESER OK."""
import sys, os, json, time, re, threading, functools, http.server, socketserver
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); PORT = int(opt('--ports', '20730')); NUR = opt('--nur', 'ABC')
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
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=DIST)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
TV = sorted(d for d in os.listdir(os.path.join(DIST, 'huelle')) if d[:1].isdigit())[-1]
def url(nb, lang='de', hash_=''):
    v = json.load(open(os.path.join(DIST, 'inhalt', nb, 'aktuell.json')))['v']
    return 'http://127.0.0.1:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s%s' % (PORT, TV, nb, v, lang, hash_)
FORT = "() => { const b = document.querySelector('.l-inhalt-fuss .l-fort b'), s = document.querySelector('.l-inhalt-fuss .l-fort span'); return b ? b.textContent + ' ' + (s ? s.textContent : '') : null; }"
FERTIG = "() => [...document.querySelectorAll('.l-toc > li .l-toc-a')].filter(a => a.querySelector('.l-fertig')).map(a => a.querySelector('.l-toc-t').textContent)"
def offen(pg, nb, extra=None):
    pg.goto(url(nb)); pg.wait_for_selector('.l-app[data-bereit]', state='attached', timeout=60000); pg.wait_for_timeout(600)
def setze(pg, kv):
    pg.evaluate("(kv) => { const K = 'digichemjn.' + __nbReader.id + '.reader.'; for (const k in kv) localStorage.setItem(K + k, kv[k]); }", kv)
def nf(pg):
    t = pg.evaluate(FORT) or ''; m = re.match(r'(\d+)', t); return (int(m.group(1)) if m else None), t
def ans_ende(pg):
    pg.evaluate("() => { const e = [...document.querySelectorAll('.l-seite:not([hidden]) .l-ende')][0]; if (e) e.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(700)
err = []
with sync_playwright() as P:
    b = P.chromium.launch()
    def ctx(handy=False):
        c = b.new_context(**(P.devices['iPhone 13'] if handy else {'viewport': {'width': 1366, 'height': 900}}))
        pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on('pageerror', lambda e: err.append(str(e))); return c, pg
    if 'A' in NUR:
        r1 = []
        for handy in (False, True):
            c, pg = ctx(handy); offen(pg, 'ml-llm-ai'); n, t = nf(pg); r1.append((handy, n, t, pg.evaluate("() => __nbReader.seite()"))); c.close()
        row('A1', all(x[1] == 0 for x in r1), '; '.join('%s: „%s“ (Seite %s)' % ('Handy' if x[0] else 'Desktop', x[2], x[3]) for x in r1))
        c, pg = ctx(); offen(pg, 'ml-llm-ai'); n0, _ = nf(pg); ans_ende(pg); n1, t1 = nf(pg); f1 = pg.evaluate(FERTIG)
        pg.reload(); pg.wait_for_selector('.l-app[data-bereit]', state='attached'); pg.wait_for_timeout(600); n2, _ = nf(pg); c.close()
        row('A2', n0 == 0 and n1 == 1 and n2 == 1 and len(f1) == 1, 'vorher %s · Ende im Bild: „%s“ %s · nach Neuladen %s' % (n0, t1, f1, n2))
        c, pg = ctx(); offen(pg, 'ml-llm-ai'); s0 = pg.evaluate("() => __nbReader.seite()")
        sichtbar = pg.evaluate("() => { const e = document.querySelector('.l-seite:not([hidden]) .l-ende'); return e ? e.getBoundingClientRect().top < innerHeight : null; }")
        pg.click('.l-seite:not([hidden]) h1', position={'x': 5, 'y': 5}); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(700)
        s1 = pg.evaluate("() => __nbReader.seite()"); n3, t3 = nf(pg); f3 = pg.evaluate(FERTIG); c.close()
        row('A3', s0 == 'k1' and s1 == 'k2' and not sichtbar and n3 == 1, '%s → %s (Ende von k1 im Bild: %s) · „%s“ %s' % (s0, s1, sichtbar, t3, f3))
        c, pg = ctx(); offen(pg, 'ml-llm-ai'); tk = pg.evaluate("() => __nbReader.tasks()")
        c1 = [t for t in tk if t['kind'] == 'code' and t['key'] == 't1'][0]; c2 = [t for t in tk if t['kind'] == 'code' and t['key'] == 't2'][0]
        setze(pg, {'code.t1': 'solved'}); pg.reload(); pg.wait_for_selector('.l-app[data-bereit]', state='attached'); pg.wait_for_timeout(600)
        n4, t4 = nf(pg); pg.evaluate("(k) => __nbReader.geh('k' + k)", c2['kap']); pg.wait_for_timeout(500); ans_ende(pg); n5, t5 = nf(pg); f5 = pg.evaluate(FERTIG); c.close()
        row('A4', n4 == 1 and n5 == 1 and len(f5) == 1, 'code.t1 (Kapitel %d) gelöst: „%s“ · Kapitel %d (code.t2 offen) bis zum Ende: „%s“ %s'
            % (c1['kap'], t4, c2['kap'], t5, f5))
        c, pg = ctx(); offen(pg, 'complex-numbers'); n6, t6 = nf(pg); setze(pg, {'task.t1': 'solved'}); pg.reload()
        pg.wait_for_selector('.l-app[data-bereit]', state='attached'); pg.wait_for_timeout(600); n7, t7 = nf(pg)
        setze(pg, {'code.t1': 'solved'}); pg.reload(); pg.wait_for_selector('.l-app[data-bereit]', state='attached'); pg.wait_for_timeout(600)
        n8, t8 = nf(pg); f8 = pg.evaluate(FERTIG); c.close()
        row('A5', n6 == 0 and n7 == 0 and n8 == 1, 'erstes Öffnen „%s“ · nur task.t1: „%s“ · task.t1 + code.t1: „%s“ %s' % (t6, t7, t8, f8))
    if 'B' in NUR:
        # Wörter, die im deutschen Lesetext von ML nichts zu suchen haben (gefunden mit werkzeug/lesetext.py; Quellen, Code und Formeln ausgenommen)
        WEG = ['programming', 'answers', 'metric', 'accuracy', 'precision', 'activation', 'units', 'sentence', 'start', 'recall']
        c, pg = ctx(); offen(pg, 'ml-llm-ai')
        txt = pg.evaluate(r"""() => { const out = {}; document.querySelectorAll('.l-seite').forEach(s => { if (s.dataset.seite === 'quellen') return;
          const k = s.cloneNode(true); k.hidden = false; k.querySelectorAll('[hidden]').forEach(x => x.hidden = false);
          k.querySelectorAll('pre,code,svg,math,.katex,script,style,textarea,.l-code,.l-code-feld,.l-quelle,.l-zit,[data-nbrw-l="en"]').forEach(x => x.remove());
          document.body.appendChild(k); out[s.dataset.seite] = k.innerText; k.remove(); }); return out; }""")
        c.close(); treffer = []
        for s, t in txt.items():
            for ln in t.split('\n'):
                if ln.startswith('Quelle') or re.search(r'\bthe (cat|dog|a)\b|\bcat sat\b', ln): continue   # Quellen-Fußnoten und Modell-Beispielsätze bleiben
                for w_ in WEG:
                    if re.search(r'(?<![A-Za-zÄÖÜäöüß])' + w_ + r'(?![A-Za-zäöüß])', ln): treffer.append('%s: %s „%s“' % (s, w_, ln.strip()[:60]))
        row('B1', not treffer, '%d Reste %s' % (len(treffer), treffer[:8]))
    if 'C' in NUR:
        # alle Kapitel offen (jede Aufgabe übersprungen), je Kapitel: Tippflächen (Rand-Kasten von .l-glos) paarweise, Absatz-Lage mit/ohne
        MESS = r"""() => { const bs = [...document.querySelectorAll('.l-seite:not([hidden]) .l-glos')].filter(b => b.offsetParent);
          const R = bs.map(b => [...b.getClientRects()]); let ueber = 0, wo = '', minH = 1e9;
          R.forEach(rs => rs.forEach(r => { minH = Math.min(minH, r.height); }));
          for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) R[i].forEach(a => R[j].forEach(c => {
            const ox = Math.min(a.right, c.right) - Math.max(a.left, c.left), oy = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
            if (ox > 0 && oy > ueber) { ueber = oy; wo = bs[i].textContent + ' / ' + bs[j].textContent; } }));
          const lage = () => [...document.querySelectorAll('.l-seite:not([hidden]) p, .l-seite:not([hidden]) li')].map(p => Math.round(p.getBoundingClientRect().top * 10) / 10);
          const l1 = lage(), st = document.createElement('style'); st.textContent = '.nbrw.l-app .l-glos{padding:0!important;margin:0!important}';
          document.head.appendChild(st); const l2 = lage(); st.remove();
          const spr = l1.filter((y, i) => Math.abs(y - l2[i]) > 0.05).length;
          return {n: bs.length, ueber: Math.round(ueber * 10) / 10, wo, minH: bs.length ? Math.round(minH * 10) / 10 : null, spr, absaetze: l1.length}; }"""
        ges = {'ueber': 0, 'spr': 0, 'n': 0, 'seiten': 0, 'minH': 1e9}; schlimm = []
        for nb in ('vorlage', 'complex-numbers', 'intro-modeling', 'sets', 'start-here', 'ml-llm-ai'):
            for breite in (390, 320):
                c = b.new_context(**dict(P.devices['iPhone 13'], viewport={'width': breite, 'height': 760})); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on('pageerror', lambda e: err.append(str(e)))
                offen(pg, nb); tk = pg.evaluate("() => __nbReader.tasks()")
                setze(pg, {('code.' if t['kind'] == 'code' else 'task.') + t['key']: 'skipped' for t in tk}); pg.reload()
                pg.wait_for_selector('.l-app[data-bereit]', state='attached'); pg.wait_for_timeout(500)
                kap = pg.evaluate("() => [...document.querySelectorAll('.l-seite')].map(s => s.dataset.seite).filter(x => /^k\\d+$/.test(x))")
                for stufe in (2,):          # Stufe 7 (13.12.2026): keine Schriftgröße mehr im Leser, nur noch Normal (2)
                    for k in kap:
                        pg.evaluate("(k) => __nbReader.geh(k)", k); pg.wait_for_timeout(260)
                        m = pg.evaluate(MESS); ges['seiten'] += 1; ges['n'] += m['n']
                        if m['n']: ges['minH'] = min(ges['minH'], m['minH'])
                        if m['ueber'] > ges['ueber']: ges['ueber'] = m['ueber']
                        ges['spr'] += m['spr']
                        if m['ueber'] > 1 or m['spr']: schlimm.append('%s %dpx S%d %s: %.1f px (%s), %d springen' % (nb, breite, stufe, k, m['ueber'], m['wo'], m['spr']))
                c.close()
        row('C1', ges['ueber'] <= 1 and not ges['spr'], '%d Seiten, %d Glossar-Wörter · größte Überlappung %.1f px · kleinste Tippfläche %.1f px · %d Absätze springen %s'
            % (ges['seiten'], ges['n'], ges['ueber'], ges['minH'], ges['spr'], schlimm[:6]))
    b.close()
row('E0', not err, '%d Seitenfehler %s' % (len(err), err[:3]))
print('R7-LESER OK' if not fails else 'FAILURES: ' + ', '.join(fails))
sys.exit(1 if fails else 0)
