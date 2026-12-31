"""Notebooks v1.91 (21.12.2026, Werkstatt N) — eine falsche Zahl zeigt der Leser rot (Einführung, Übung 3).
    python3 tests/regress/nb_einfuehrung_r2.py [--dist dist]
  F2  Übung 3 mit falscher Zahl → Feld mit rotem Rand (Rotanteil des Randes am größten) und darunter „Stimmt noch nicht“
  F3  keine Seitenfehler
(n2, 27.12.2026: F1 prüfte den Text des alten Kapitels 3, den es nicht mehr gibt.)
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
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        for lang in ("de",):
            pg = b.new_page(viewport={"width": 1366, "height": 900}); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=start-here&v=%s&lang=%s#k3" % (port, tv, v, lang)); pg.wait_for_timeout(2500)
            pg.evaluate("() => __nbReader.geh('k3')"); pg.wait_for_timeout(500)
            if lang == "de":
                inp = pg.locator('.nbrw-task[data-task="t3"] input.nbrw-input')
                inp.nth(0).fill("99")
                pg.locator('.nbrw-task[data-task="t3"] .nbrw-check').first.click(); pg.wait_for_timeout(600)
                f2 = pg.evaluate("""() => { const i = document.querySelector('.nbrw-task[data-task="t3"] input.nbrw-input'); const c = getComputedStyle(i).borderTopColor;
                  const m = c.match(/\\d+/g).map(Number); const fm = i.parentElement.querySelector('.l-fm') || document.querySelector('.nbrw-task[data-task="t3"] .l-fm');
                  return { farbe: c, rot: m[0] > m[1] + 40 && m[0] > m[2] + 40, text: fm ? fm.textContent.trim() : '' } }""")
            pg.close()
        b.close()
    row("F2", f2["rot"] and f2["text"] == "Stimmt noch nicht", "Rand %s (rot %s), Zeile „%s“" % (f2["farbe"], f2["rot"], f2["text"]))
    row("F3", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB EINFUEHRUNG R2 OK" if not fails else "NB EINFUEHRUNG R2 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
