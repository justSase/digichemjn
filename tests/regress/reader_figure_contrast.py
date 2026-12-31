"""Dark theme: every text in a figure can be read (track T, 28.12.2026).

Found by looking through 1.94: in Machine Learning 9.1 the words at the points were black on black.
    python3 tests/regress/reader_figure_contrast.py [--dist dist]
  C1  all chapters, German, laptop, dark: contrast of each figure text against its background >= 3 : 1
  C2  no drawn mark of a figure disappears: fill or edge has at least 1.5 : 1 against the background
C2 red on 1.94: the three black centres of k-means (Machine Learning 8.1). C1 red on 98b61b6: 8 words of ml-llm-ai k9 at 1.2 : 1. exit 0 = OK."""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

A = sys.argv[1:]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIST = os.path.abspath(A[A.index("--dist") + 1]) if "--dist" in A else os.path.join(ROOT, "dist")
JS = """() => { const lum = c => { const m = (c.match(/[\\d.]+/g) || []).map(Number); if (m.length < 3 || m[3] === 0) return null;
  const f = m.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
const back = e => { for (let x = e; x; x = x.parentElement) { const l = lum(getComputedStyle(x).backgroundColor); if (l !== null) return l; } return 1; };
let n = 0; const low = []; document.querySelectorAll('.l-seite:not([hidden]) svg text').forEach(t => { if (!t.getBoundingClientRect().width || !t.textContent.trim()) return;
  const l = lum(getComputedStyle(t).fill); if (l === null) return; n++; const b = back(t.closest('svg').parentElement), c = (Math.max(l, b) + .05) / (Math.min(l, b) + .05);
  if (c < 3) low.push(t.textContent.trim().slice(0, 20) + ' ' + c.toFixed(1)); }); const gone = {}; document.querySelectorAll('.l-seite:not([hidden]) svg:not([aria-hidden=true]) :is(path, use, circle, rect, line, polyline)').forEach(e => { if (e.closest('defs, clipPath, button') || !e.closest('.l-abb-bild, .l-abb')) return;
  const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (r.width < 3 && r.height < 3 || s.visibility === 'hidden' || +s.opacity < .3) return; const b = back(e.closest('svg').parentElement);
  const cs = [[s.fill, s.fillOpacity], [s.stroke, s.strokeOpacity]].filter(x => x[0] !== 'none' && +x[1] > .3).map(x => lum(x[0])).filter(x => x !== null).map(l => (Math.max(l, b) + .05) / (Math.min(l, b) + .05));
  if (cs.length && Math.max(...cs) < 1.5) { const k = s.fill + '/' + s.stroke; gone[k] = (gone[k] || 0) + 1; } });
return [n, low, Object.entries(gone).map(x => x[1] + ' x ' + x[0])]; }"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Handler, directory=DIST))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
hull = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
count, bad, bad2 = 0, [], []
with sync_playwright() as p:
    chrome = os.environ.get("DIGICHEM_CHROME")
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": chrome} if chrome else {}))
    for nb in sorted(os.listdir(os.path.join(DIST, "inhalt"))):
        with open(os.path.join(DIST, "inhalt", nb, "aktuell.json"), encoding="utf-8") as fh:
            v = json.load(fh)["v"]
        pg = b.new_context(viewport={"width": 1366, "height": 900}, color_scheme="dark", locale="de-DE").new_page()
        pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
        k = 1
        while True:
            pg.goto("about:blank")
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de#k%d" % (srv.server_address[1], hull, nb, v, k))
            pg.wait_for_selector(".l-app[data-bereit]", state="attached")
            if k > pg.evaluate("document.querySelectorAll('.l-toc > li:not(.l-neben-li):not(.l-trenn)').length"):
                break
            pg.wait_for_timeout(350)
            for y in range(0, pg.evaluate("document.documentElement.scrollHeight"), 700):
                pg.evaluate("y => scrollTo(0, y)", y)
                pg.wait_for_timeout(40)
            n, low, gone = pg.evaluate(JS)
            count += n
            if (nb, k) == ("ml-llm-ai", 5):      # the black boundary lies on the coloured plane, not on the ground of the page
                gone = [x for x in gone if x != "1 x none/rgb(0, 0, 0)"]
            if gone:
                bad2.append("%s k%d: %s" % (nb, k, "; ".join(gone)))
            if low:
                bad.append("%s k%d: %s" % (nb, k, ", ".join(low[:8])))
            k += 1
    b.close()
print("C1   %s  %d figure texts, too weak: %s" % ("ok  " if count and not bad else "RED ", count, bad or "none"))
print("C2   %s  marks that disappear: %s" % ("RED " if bad2 else "ok  ", bad2 or "none"))
print("FIGURE CONTRAST " + ("OK" if count and not bad and not bad2 else "RED"))
sys.exit(0 if count and not bad and not bad2 else 1)
