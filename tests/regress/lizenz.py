r"""Runde 6 (29.11.2026, Sase: Lizenz CC BY-SA 4.0 für die Notebooks — Texte, Abbildungen, Code). Werkstatt N.
    python3 tests/regress/lizenz.py [--dist dist] [--port 20999]

  L1  Jede der 6 .ipynb trägt in den Metadaten license = {name: "CC BY-SA 4.0", spdx: "CC-BY-SA-4.0",
      url: "https://creativecommons.org/licenses/by-sa/4.0/"} — gleich wie META im Toolkit
  L2  Im Leser (lesen.html aus dist/), Seite „Quellen und Lizenz“, de und en, steht ein Link auf
      https://creativecommons.org/licenses/by-sa/4.0/ mit dem Text „CC BY-SA 4.0“ — in allen 6 Notebooks
Gegenprobe: v1.89u rot in L1. exit 0 = LIZENZ OK."""
import sys, os, json, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt('--dist', os.path.join(ROOT, 'dist'))); PA = int(opt('--port', '20999'))
URL = "https://creativecommons.org/licenses/by-sa/4.0/"
fails = []
def row(n, ok, det):
    print('%-3s %s  %s' % (n, 'ok ' if ok else 'RED', det), flush=True)
    if not ok: fails.append(n)
src = open(os.path.join(ROOT, 'toolkit', 'chapter_template.py'), encoding='utf-8').read()
meta_ok = '"licence": "CC BY-SA 4.0"' in src and '"licence_url": "%s"' % URL in src
nbs = sorted(glob.glob(os.path.join(ROOT, 'notebooks', '*', '*_v*.ipynb')))
bad = []
for f in nbs:
    m = json.load(open(f, encoding='utf-8'))['metadata'].get('license') or {}
    if not (m.get('name') == 'CC BY-SA 4.0' and m.get('spdx') == 'CC-BY-SA-4.0' and m.get('url') == URL): bad.append(os.path.basename(f))
row('L1', len(nbs) == 6 and not bad and meta_ok, '%d Notebooks, ohne Lizenz in den Metadaten: %s; META im Toolkit CC BY-SA 4.0: %s' % (len(nbs), bad or 'keine', meta_ok))
sys.path.insert(0, os.path.join(ROOT, '..', '..', 'werkzeug'))
import functools, http.server, socketserver, threading, tempfile
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
tmp = tempfile.mkdtemp(prefix='liz_')
for x in ('huelle', 'inhalt'): os.symlink(os.path.join(DIST, x), os.path.join(tmp, x))
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PA), functools.partial(Q, directory=tmp)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
TV = sorted(d for d in os.listdir(os.path.join(DIST, 'huelle')) if d[:1].isdigit())[-1]
from playwright.sync_api import sync_playwright
erg = {}
with sync_playwright() as P:
    b = P.chromium.launch()
    for nb in sorted(x for x in os.listdir(os.path.join(DIST, 'inhalt')) if os.path.isdir(os.path.join(DIST, 'inhalt', x))):
        v = json.load(open(os.path.join(DIST, 'inhalt', nb, 'aktuell.json')))['v']
        for lang in ('de', 'en'):
            pg = b.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.goto('http://127.0.0.1:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s' % (PA, TV, nb, v, lang))
            pg.wait_for_selector('.l-app[data-bereit]', state='attached', timeout=60000); pg.wait_for_timeout(500)
            pg.evaluate("() => __nbReader.geh('quellen')"); pg.wait_for_timeout(300)
            erg['%s/%s' % (nb, lang)] = pg.evaluate("""(u) => { const S = document.querySelector('section.l-seite[data-seite=quellen]');
                return !!S && !S.hidden && [...S.querySelectorAll('a')].some(a => a.href === u && /CC BY-SA 4\\.0/.test(a.textContent) && a.getClientRects().length > 0); }""", URL)
            pg.close()
    b.close()
srv.shutdown()
ohne = [k for k, v in erg.items() if not v]
row('L2', len(erg) == 12 and not ohne, '%d Seiten „Quellen und Lizenz“ (6 × de/en), ohne sichtbaren Lizenz-Link: %s' % (len(erg), ohne or 'keine'))
print('LIZENZ OK' if not fails else 'FAILURES: ' + ', '.join(fails))
sys.exit(1 if fails else 0)
