"""What the reader's text says is where the text says it is (track T, 28.12.2026; found by looking through 1.94).

    python3 tests/regress/reader_text_places.py [--dist dist]
  T1  phone, German and English: no line starts with the punctuation that follows a glossary word (Modeling 2 and 5)
  T2  no page shows raw powers such as e^{iφ} (conclusion of Complex)
  T3  no text sends the reader to an appendix, or to numbers "under the sliders" or in a title that is not there
  T4  a figure that has only buttons does not say "drag the slider" (Machine Learning 7.1 and 9.1)
  T5  the numbers of a figure are the same in both languages (English showed 0.00 for 0.0061)
  T6  1600 and 1920: the numbers of a figure stay in its box and off each other, also with the sliders at the end
red on 98b61b6 in all six. exit 0 = OK."""
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

A = sys.argv[1:]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIST = os.path.abspath(A[A.index("--dist") + 1]) if "--dist" in A else os.path.join(ROOT, "dist")
JS = """() => { const P = document.querySelector('.l-seite:not([hidden])'), T = [[], [], [], []], text = P.innerText;
P.querySelectorAll('.l-glos').forEach(b => { let n = b.nextSibling, q = b; while (n && !n.textContent) n = n.nextSibling;
  while (!n && q.parentElement && !/^(P|LI|DIV)$/.test(q.parentElement.tagName)) { q = q.parentElement; n = q.nextSibling; }
  if (!n || !/^[.,;:!?)]/.test(n.textContent)) return; const r = document.createRange(), t = n.nodeType === 3 ? n : document.createTreeWalker(n, 4).nextNode();
  r.setStart(t, 0); r.setEnd(t, 1); const a = r.getBoundingClientRect(), z = [...b.getClientRects()].pop(); if (z && a.width && a.top > z.bottom - 8) T[0].push(b.textContent + n.textContent.slice(0, 12)); });
(text.match(/\\S*\\^\\{\\S*/g) || []).forEach(x => T[1].push(x));
(text.match(/im Anhang|Der Anhang|in the appendix|The appendix|unter den Schiebereglern|under the sliders|rechten Titel|right-hand title|Anzeige darunter|readout below/g) || []).forEach(x => T[2].push(x));
P.querySelectorAll('.l-abb').forEach(f => { const h = f.querySelector('.l-abb-hinweis'); if (h && !f.querySelector('.l-range:not([hidden])') && /Regler|slider/.test(h.textContent)) T[3].push(h.textContent); });
P.querySelectorAll('.l-regler').forEach(e => { if (e.querySelector('.l-range:not([hidden])')) return; const h = [...P.querySelectorAll('.l-abb-hinweis')].find(x => e.compareDocumentPosition(x) & 4); if (h && /Regler|slider/.test(h.textContent)) T[3].push(h.textContent); });
return T; }"""

# the drawn text, not the element: a value can run out of an element that is itself in place
BOX = """() => { const bad = []; document.querySelectorAll('.l-seite:not([hidden]) .l-abb').forEach(f => { const F = f.getBoundingClientRect();
  const B = [...f.querySelectorAll('.l-zahl b')].map(b => { const r = document.createRange(); r.selectNodeContents(b); return [b.textContent, r.getBoundingClientRect()]; }).filter(x => x[1].width);
  B.forEach(([t, r], i) => { if (r.right > F.right - 8) bad.push('out: ' + t); B.slice(i + 1).forEach(([u, q]) => {
    if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 4) bad.push(t + ' on ' + u); }); }); }); return bad; }"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Handler, directory=DIST))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
hull = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
bad, pages = [[], [], [], [], [], []], 0
with sync_playwright() as p:
    chrome = os.environ.get("DIGICHEM_CHROME")
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": chrome} if chrome else {}))
    for nb in sorted(os.listdir(os.path.join(DIST, "inhalt"))):
        with open(os.path.join(DIST, "inhalt", nb, "aktuell.json"), encoding="utf-8") as fh:
            v = json.load(fh)["v"]
        for lang in ("de", "en"):
            pg = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True).new_page()
            pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
            url = "http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s#" % (srv.server_address[1], hull, nb, v, lang)
            pg.goto(url + "k1")
            pg.wait_for_selector(".l-app[data-bereit]", state="attached")
            n = pg.evaluate("document.querySelectorAll('.l-toc > li:not(.l-neben-li):not(.l-trenn)').length")
            for page in ["einf"] + ["k%d" % (i + 1) for i in range(n)] + ["fazit"]:
                pg.goto("about:blank")
                pg.goto(url + page)
                pg.wait_for_selector(".l-app[data-bereit]", state="attached")
                pg.wait_for_timeout(350)
                for y in range(0, pg.evaluate("document.documentElement.scrollHeight"), 700):
                    pg.evaluate("y => scrollTo(0, y)", y)
                    pg.wait_for_timeout(40)
                pages += 1
                for i, found in enumerate(pg.evaluate(JS)):
                    bad[i] += ["%s %s %s: %s" % (nb, lang, page, x) for x in found]
            pg.context.close()
        shown = []
        for lang in ("de", "en"):
            with open(os.path.join(DIST, "inhalt", nb, v, "lesefassung.%s.html" % lang), encoding="utf-8") as fh:
                html = fh.read()
            shown.append([re.sub(r"[^0-9]", "", re.sub(r"<[^>]+>", "", x)) for x in re.findall(r"nbread-k'[^>]*>.*?<b[^>]*>(.*?)</b>", html)])
        bad[4] += ["%s: %s | %s" % (nb, x, y) for x, y in zip(*shown) if x != y]
        for width in (1600, 1920):
            pg = b.new_context(viewport={"width": width, "height": 1080}).new_page()
            pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
            for k in range(1, n + 1):
                pg.goto("about:blank")
                pg.goto(url.replace("lang=en", "lang=de") + "k%d" % k)
                pg.wait_for_selector(".l-app[data-bereit]", state="attached")
                for f in pg.locator(".l-seite:not([hidden]) .l-abb").all():
                    f.scroll_into_view_if_needed()
                    pg.wait_for_timeout(400)
                for state in ("start", "sliders at the end"):
                    bad[5] += ["%s k%d %d %s: %s" % (nb, k, width, state, x) for x in pg.evaluate(BOX)]
                    pg.evaluate("""() => document.querySelectorAll('.l-seite:not([hidden]) .l-abb input.l-range:not([hidden])').forEach(r => {
                      r.value = r.max; r.dispatchEvent(new Event('input', { bubbles: true })); })""")
                    pg.wait_for_timeout(250)
            pg.context.close()
    b.close()
for i, x in enumerate(bad):
    print("T%d   %s  %s" % (i + 1, "RED " if x or not pages else "ok  ", x[:8] or "%d pages" % pages))
print("TEXT PLACES " + ("RED" if any(bad) or not pages else "OK"))
sys.exit(1 if any(bad) or not pages else 0)
