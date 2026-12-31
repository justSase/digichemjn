"""Every exercise can be answered in the reader, and its text names only controls that are there (track T, 27.12.2026).

    python3 tests/regress/reader_exercises.py [--dist dist] [--nb sets,…]
Found by reading through 1.94: six exercises of Modeling showed their question without a field, and one of Complex asked
for sliders the reader does not have. All notebooks, German and English, as a guest (every chapter open), hints opened.
  X1  every exercise card has something to answer with (number field, option or code editor) and a visible button to check
  X2  text and hints of a card name only controls that exist: sliders, dragging and menus in the card itself or in the
      figure of the same chapter; "you type nothing" only where there is no field; no "readout" the card does not show
  X3  no words glued together from a table or a live line ("(target 3.00)φ₁")
  X4  every figure card shows a picture (Sets had lost all its German figures, 27.12.2026)
  X5  "the digits fit, but not the order of magnitude" only when they do: the right value shifted by 10 or 1000 gets the
      sentence, a whole number more than 5 % beside such a value does not (Complex 8: "1" for 700, also in 1.94)
exit 0 = READER EXERCISES OK."""
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1:]


def opt(key, default=None):
    return A[A.index(key) + 1] if key in A else default


DIST = os.path.abspath(opt("--dist", os.path.join(os.path.dirname(os.path.dirname(HERE)), "dist")))
CHROME = os.environ.get("DIGICHEM_CHROME")
SLIDER = r"\b(schiebe)?regler\w*|\bschieb\w*|\bsliders?\b|\bdrag(ging)?\b|\bzieh\w* (am|an der|an dem)\b"
ABOVE = r"\boben\b|\babbildung|\babove\b|\bfigure\b|\bvisuali"      # sliders of the figure count when the text points to it
MENU = r"\bauswahlmen\w*|\bdropdown\b|\bdrop-down\b"
NOTYPE = r"tippst nichts|nichts ein(tippen|geben)|do not type|type nothing|don't type"
READOUT = r"\bdie anzeige\b|\bunter der anzeige\b|\bthe readout\b"
ANSWERS = """k => { const t = document.querySelector('.nbrw-task[data-task="' + k + '"]');
  try { return JSON.parse(atob(t.getAttribute('data-a'))).f.map(x => x[1]) } catch (e) { return null } }"""
DIGITS = {"de": "Die Ziffern passen", "en": "The digits fit"}
GLUED = r"\d\)[A-Za-zÄÖÜäöüα-ω|]|[a-zäöü]\)[A-ZÄÖÜ][a-zäöü]"
CARD = """(code) => { const s = document.querySelector('.l-seite:not([hidden])'), c = s.querySelector(code ? '.l-code' : '.l-aufg:not(.l-code)');
  if (!c) return null; const seen = e => !!e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden';
  const n = (r, q) => [...r.querySelectorAll(q)].filter(seen).length;
  return { inputs: n(c, '.nbrw-input') + n(c, '.l-opt, .nbrw-opt') + n(c, 'textarea'), button: n(c, '.nbrw-check, .nbrw-run'),
    fields: n(c, '.nbrw-input'), ranges: n(c, 'input[type=range]'), figRanges: n(s, '.l-abb input[type=range], .l-abb .l-segb, input.l-range'),
    menus: n(s, '.l-segb, select'), readout: n(c, '.l-ablesen'), text: c.innerText }; }"""
fails = []


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", detail), flush=True)
    if not ok:
        fails.append(name)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=DIST))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
HULL = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
bad = {"X1": [], "X2": [], "X3": [], "X4": [], "X5": []}
count = figures = shifted = 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
    for nb in [n for n in sorted(os.listdir(os.path.join(DIST, "inhalt"))) if opt("--nb") is None or n in opt("--nb").split(",")]:
        with open(os.path.join(DIST, "inhalt", nb, "aktuell.json"), encoding="utf-8") as fh:
            ver = json.load(fh)["v"]
        for lang in ("de", "en"):
            pg = b.new_context(viewport={"width": 1366, "height": 900}).new_page()
            pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")      # the guided tour would cover the page
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (srv.server_address[1], HULL, nb, ver, lang))
            pg.wait_for_selector(".l-app[data-bereit]", state="attached")
            pg.wait_for_timeout(500)
            # by chapter, not by task: a card without a field is no task for the reader and would be missed
            n = pg.evaluate("() => document.querySelectorAll('.l-seite[data-seite^=k]').length")
            for k in range(1, n + 1):
                pg.evaluate("(k) => __nbReader.geh('k' + k, 'abbildung')", k)
                pg.wait_for_timeout(150)
                for name, there in pg.evaluate("""() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-abb')].map(f => [f.innerText.slice(0, 60),
                      [...f.querySelectorAll('svg, img, canvas')].some(e => e.getBoundingClientRect().width > 150)])"""):
                    figures += 1
                    if not there:
                        bad["X4"].append("%s %s k%d: %s" % (nb, lang, k, name.replace("\n", " / ")))
                for part in ("uebung", "code"):
                    pg.evaluate("([k, s]) => __nbReader.geh('k' + k, s)", [k, part])
                    pg.wait_for_timeout(100)
                    for _ in range(4):
                        h = pg.query_selector(".l-seite:not([hidden]) .l-aufg:not(.l-code) button:has-text('%s')" % ("Hinweis" if lang == "de" else "Hint"))
                        if part == "uebung" and h and h.is_visible() and not re.search("ausblenden|hide", h.inner_text(), re.I):
                            h.click()
                            pg.wait_for_timeout(40)
                    c = pg.evaluate(CARD, part == "code")
                    task = pg.evaluate("""() => { const c = document.querySelector('.l-seite:not([hidden]) .l-aufg:not(.l-code)'), t = c && c.querySelector('.nbrw-task'); return t && t.dataset.task; }""")
                    right = pg.evaluate(ANSWERS, task) if part == "uebung" and task else None
                    if right:
                        card = pg.locator(".l-seite:not([hidden]) .l-aufg:not(.l-code)").first
                        for i, e in enumerate(right[:card.locator("input.nbrw-input").count()]):
                            tries = [(e * f, True) for f in (10, 1000) if e] + [(t, False) for t in range(1, 10) for z in (-3, -2, -1) if e > 0 and 0.05 * e * 10**z < abs(t - e * 10**z) <= 0.5][:2]
                            for v, fits in tries:
                                for j, x in enumerate(right[:card.locator("input.nbrw-input").count()]):
                                    card.locator("input.nbrw-input").nth(j).fill(repr(v if j == i else x))
                                card.locator(".nbrw-check").first.click()
                                pg.wait_for_timeout(30)
                                shifted += 1
                                said = card.locator(".nbrw-task").first.inner_text()
                                own = not re.search("Dieser Wert stimmt noch nicht|This value is not right yet|" + "|".join(DIGITS.values()), said)      # a sentence of the exercise goes first
                                if (DIGITS[lang] in said) != fits and not (fits and own):
                                    bad["X5"].append("%s %s k%d field %d: %r for %r · %s" % (nb, lang, k, i + 1, v, e, "says the digits fit" if not fits else "does not say that the digits fit"))
                    if c is None:
                        continue
                    count += 1
                    tag, text = "%s %s k%d %s" % (nb, lang, k, part), c["text"]
                    if not c["inputs"] or not c["button"]:
                        bad["X1"].append("%s: %d inputs, %d buttons · %s" % (tag, c["inputs"], c["button"], text[:60].replace("\n", " / ")))
                    if part == "code":      # words of a program are no controls
                        continue
                    for pat, there, what in ((SLIDER, c["ranges"] or c["figRanges"] and re.search(ABOVE, text, re.I), "slider"), (MENU, c["menus"], "menu"),
                                             (NOTYPE, not c["fields"], "typing nothing"), (READOUT, c["readout"], "readout")):
                        m = re.search(pat, text, re.I)
                        if m and not there:
                            bad["X2"].append("%s: names a %s that is not there · …%s…" % (tag, what, text[max(0, m.start() - 40):m.end() + 30].replace("\n", " ")))
                    m = re.search(GLUED, text)
                    if m:
                        bad["X3"].append("%s: …%s…" % (tag, text[max(0, m.start() - 30):m.end() + 20].replace("\n", " ")))
            pg.context.close()
    b.close()
for key, what in (("X1", "without a field or a button"), ("X2", "that name a control the reader does not have"), ("X3", "with words glued together"), ("X4", "%d figures, without a picture" % figures),
                  ("X5", "%d shifted values, with the wrong sentence" % shifted)):
    for x in bad[key][:12]:
        print("     · " + x)
    row(key, count > 0 and not bad[key], "%d exercise cards, %s: %d" % (count, what, len(bad[key])))
print("READER EXERCISES OK" if not fails else "READER EXERCISES RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
