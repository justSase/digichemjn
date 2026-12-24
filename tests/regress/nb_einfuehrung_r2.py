"""Notebooks v1.91 (21.12.2026, Werkstatt N) — Kap. 3 der Einführung beschreibt die Farbe so, wie der Leser sie zeigt.
    python3 tests/regress/nb_einfuehrung_r2.py [--dist dist]
  F1  Kap. 3 (de/en): kein „Eine falsche Zahl erscheint nie rot“ / „never shown in red“; dafür roter Rand und „Stimmt noch nicht“
      („Not right yet“), wie der Leser es zeigt
  F2  der Leser tut das wirklich: Übung 3 mit falscher Zahl → Feld mit rotem Rand (Rotanteil des Randes am größten) und darunter
      „Stimmt noch nicht“
  F3  keine Seitenfehler
exit 0 = NB EINFUEHRUNG R2 OK."""
import sys, os, re, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    port = serve().server_address[1]; v = json.load(open(os.path.join(DIST, "inhalt", "start-here", "aktuell.json")))["v"]
    from playwright.sync_api import sync_playwright
    fehler, f1 = [], []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        for lang, alt, neu in (("de", r"nie rot", ["roten Rand", "Stimmt noch nicht"]), ("en", r"never shown in red", ["red frame", "Not right yet"])):
            pg = b.new_page(viewport={"width": 1366, "height": 900}); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=start-here&v=%s&lang=%s#k3" % (port, tv, v, lang)); pg.wait_for_timeout(2500)
            pg.evaluate("() => __nbReader.geh('k3')"); pg.wait_for_timeout(500)
            t = pg.evaluate("() => [...document.querySelectorAll('.l-seite')].find(e => e.getClientRects().length).innerText")
            f1.append((not re.search(alt, t) and all(x in t for x in neu), "%s: alt %d×, neu %s" % (lang, len(re.findall(alt, t)), [x for x in neu if x in t])))
            if lang == "de":
                inp = pg.locator('.nbrw-task[data-task="t3"] input.nbrw-input')
                inp.nth(0).fill("99"); inp.nth(1).fill("1")
                pg.locator('.nbrw-task[data-task="t3"] .nbrw-check').first.click(); pg.wait_for_timeout(600)
                f2 = pg.evaluate("""() => { const i = document.querySelector('.nbrw-task[data-task="t3"] input.nbrw-input'); const c = getComputedStyle(i).borderTopColor;
                  const m = c.match(/\\d+/g).map(Number); const fm = i.parentElement.querySelector('.l-fm') || document.querySelector('.nbrw-task[data-task="t3"] .l-fm');
                  return { farbe: c, rot: m[0] > m[1] + 40 && m[0] > m[2] + 40, text: fm ? fm.textContent.trim() : '' } }""")
            pg.close()
        b.close()
    row("F1", all(x[0] for x in f1), " · ".join(x[1] for x in f1))
    row("F2", f2["rot"] and f2["text"] == "Stimmt noch nicht", "Rand %s (rot %s), Zeile „%s“" % (f2["farbe"], f2["rot"], f2["text"]))
    row("F3", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB EINFUEHRUNG R2 OK" if not fails else "NB EINFUEHRUNG R2 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
