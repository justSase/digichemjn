"""Fields to type in: no zoom on the phone, all fields of a row level (track T, 28.12.2026).

    python3 tests/regress/reader_fields.py [--dist dist] [--firefox BINARY --geckodriver BINARY]
  F1  phone, and a wide screen with touch (iPad): every text field has letters of at least 16 px (iOS zooms in below that);
      the coloured layer lies exactly under the code field
  F2  1366, 2560 and phone: the fields of one row stand at the same height, before and after a wrong answer
  F3  Firefox at 2560: as F2 for the start of each page (only with --firefox)
red on 1.94: F1 (code field 14.5 px, margin note 14 px), F3 (Sets 1). exit 0 = OK."""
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
SIZE = """() => { const bad = [], P = document.querySelector('.l-app');
P.querySelectorAll('textarea, input:not([type=range]):not([type=radio]):not([type=checkbox])').forEach(e => { const s = parseFloat(getComputedStyle(e).fontSize);
  if (s < 16) bad.push((e.className || e.type) + ' ' + s + ' px'); });
P.querySelectorAll('.l-code-feld .l-ta').forEach(e => { const a = getComputedStyle(e), h = e.parentNode.querySelector('.l-hl'), b = getComputedStyle(h);
  if (!e.offsetParent) return; for (const k of ['fontSize', 'lineHeight', 'fontFamily', 'paddingLeft', 'paddingTop']) if (a[k] !== b[k]) bad.push('layers differ: ' + k); });
// fields that are built only on demand: measured on the same classes
[['div', 'l-rand-notiz', 'textarea'], ['textarea', 'l-wahl-text', ''], ['input', 'l-eingabe', '']].forEach(([t, c, inner]) => { let e = document.createElement(t); e.className = c; const top = e;
  if (inner) { const x = document.createElement(inner); e.appendChild(x); e = x; } P.appendChild(top); const s = parseFloat(getComputedStyle(e).fontSize); top.remove(); if (s < 16) bad.push(c + ' ' + s + ' px'); });
return [...new Set(bad)]; }"""
LEVEL = """() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-felder')].flatMap(f => { const B = [...f.querySelectorAll('input')].map(i => i.getBoundingClientRect()).filter(r => r.width);
  const out = []; B.forEach((a, i) => B.slice(i + 1).forEach(b => { const d = Math.abs(a.top - b.top); if (d > 1 && d < a.height) out.push('off by ' + d.toFixed(0) + ' px'); }));
  B.forEach(r => { if (r.right > innerWidth) out.push('out of the window'); }); return out; })"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Handler, directory=DIST))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
hull = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
IDS = sorted(os.listdir(os.path.join(DIST, "inhalt")))


def url(host, nb, lang, k):
    with open(os.path.join(DIST, "inhalt", nb, "aktuell.json"), encoding="utf-8") as fh:
        v = json.load(fh)["v"]
    return "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s#k%d" % (host, srv.server_address[1], hull, nb, v, lang, k)


bad, seen, fails = {"F1": [], "F2": [], "F3": []}, {"F1": 0, "F2": 0, "F3": 0}, 0
chapters = {}
TOUR = "try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"
with sync_playwright() as p:
    chrome = os.environ.get("DIGICHEM_CHROME")
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": chrome} if chrome else {}))
    for w, h, touch in ((390, 844, True), (1180, 820, True), (1366, 900, False), (2560, 1440, False)):
        for nb in IDS:
            for lang in ("de", "en"):
                pg = b.new_context(viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch).new_page()
                pg.add_init_script(TOUR)
                k = 1
                while k == 1 or k <= chapters[nb]:
                    pg.goto("about:blank")
                    pg.goto(url("leser.test", nb, lang, k))
                    pg.wait_for_selector(".l-app[data-bereit]", state="attached")
                    chapters[nb] = pg.evaluate("document.querySelectorAll('.l-toc > li:not(.l-neben-li):not(.l-trenn)').length")
                    pg.wait_for_timeout(200)
                    where = "%s %s %d k%d: " % (nb, lang, w, k)
                    if touch:
                        seen["F1"] += 1
                        bad["F1"] += [where + x for x in pg.evaluate(SIZE)]
                    seen["F2"] += 1
                    bad["F2"] += [where + x for x in pg.evaluate(LEVEL)]
                    if pg.evaluate("""() => { const f = document.querySelector('.l-seite:not([hidden]) .l-felder'); if (!f) return false;
                          const i = f.querySelector('input'); i.value = '98765'; i.dispatchEvent(new Event('input', { bubbles: true }));
                          f.closest('.l-aufg').querySelector('.nbrw-check').click(); return true; }"""):
                        pg.wait_for_timeout(250)
                        bad["F2"] += [where + "after a wrong answer " + x for x in pg.evaluate(LEVEL)]
                    k += 1
                pg.context.close()
    b.close()
if "--firefox" in A:
    from selenium import webdriver
    from selenium.webdriver.firefox.options import Options
    from selenium.webdriver.firefox.service import Service
    o = Options()
    o.add_argument("-headless")
    o.binary_location = A[A.index("--firefox") + 1]
    d = webdriver.Firefox(options=o, service=Service(A[A.index("--geckodriver") + 1]))
    try:
        d.set_window_size(2560, 1440)
        for nb in IDS:
            for k in range(1, chapters[nb] + 1):
                d.get("about:blank")
                d.get(url("localhost", nb, "de", k))
                d.execute_script(TOUR)
                for _ in range(100):
                    if d.execute_script("return !!document.querySelector('.l-app[data-bereit]')"):
                        break
                    threading.Event().wait(.1)
                threading.Event().wait(.4)
                seen["F3"] += 1
                bad["F3"] += ["%s k%d: %s" % (nb, k, x) for x in d.execute_script("return (" + LEVEL + ")()")]
    finally:
        d.quit()
for k, v in bad.items():
    if k == "F3" and "--firefox" not in A:
        print("F3   --    not run (no --firefox)")
        continue
    red = bool(v) or not seen[k]
    fails += red
    print("%s   %s  %s" % (k, "RED " if red else "ok  ", v[:8] or "%d pages" % seen[k]))
print("READER FIELDS " + ("RED" if fails else "OK"))
sys.exit(1 if fails else 0)
