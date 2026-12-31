"""Notebooks v1.91 (21.12.2026, Werkstatt N) — Profil-Satz und Reglernamen in allen Notebooks.
    python3 tests/regress/nb_texte_r1.py [--dist dist]
  P1  „Über dieses Notebook“ (de/en) nennt kein Profil als Fach: kein „Biophysics-Notebook“, „Bioinformatics-Notebook“,
      „This is a Biophysics/Bioinformatics notebook“ — der Profilname ist ein Standard, kein Fach
  P2  Reglernamen in der deutschen Fassung sind deutsch: keiner aus step, part, answer, answered, width, week, operation, apart,
      side, set, density, degree, lr, epochs, form
  P3  keine Seitenfehler
exit 0 = NB TEXTE R1 OK."""
import sys, os, re, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
EN = {"step", "part", "answer", "answered", "width", "week", "operation", "apart", "side", "set", "density", "degree", "lr", "epochs", "form"}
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
    port = serve().server_address[1]
    nbs = sorted(n for n in os.listdir(os.path.join(DIST, "inhalt")) if os.path.isfile(os.path.join(DIST, "inhalt", n, "aktuell.json")))
    from playwright.sync_api import sync_playwright
    fehler, p1, p2 = [], [], []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        for nb in nbs:
            v = json.load(open(os.path.join(DIST, "inhalt", nb, "aktuell.json")))["v"]
            for lang in ("de", "en"):
                pg = b.new_page(viewport={"width": 1366, "height": 900}); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
                pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s#einf" % (port, tv, nb, v, lang)); pg.wait_for_timeout(2500)
                pg.evaluate("() => __nbReader.geh('einf')"); pg.wait_for_timeout(400)
                t = pg.evaluate("() => [...document.querySelectorAll('.l-seite')].find(e => e.getClientRects().length).innerText")
                for m in re.finditer(r"(Biophysics|Bioinformatics)[- ]Notebook|This is a (Biophysics|Bioinformatics) notebook|Dies ist ein \S+-Notebook", t):
                    p1.append("%s/%s: „%s“" % (nb, lang, m.group(0)))
                if lang == "de":
                    seiten = pg.evaluate("() => [...document.querySelectorAll('.l-seite')].map(e => e.id || e.dataset.seite)")
                    for sid in seiten:
                        pg.evaluate("(s) => __nbReader.geh(s)", sid); pg.wait_for_timeout(250)
                        for n in pg.evaluate("() => { const m = [...document.querySelectorAll('.l-seite')].find(e => e.getClientRects().length); return m ? [...m.querySelectorAll('.l-rname')].map(e => e.textContent.trim()) : [] }"):
                            if n in EN: p2.append("%s/%s: %s" % (nb, sid, n))
                pg.close()
        b.close()
    row("P1", not p1, "%d Stellen %s" % (len(p1), p1[:6]))
    row("P2", not p2, "%d englische Reglernamen %s" % (len(p2), p2[:20]))
    row("P3", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB TEXTE R1 OK" if not fails else "NB TEXTE R1 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
