"""Stufe 9i.1 (21.12.2026, Werkstatt N) — stufe9i1-leser: die Seite ist nie breiter als das Fenster.
    python3 tests/regress/leser_r18.py [--dist dist]
Unsichtbarer Text für Screenreader (.l-sr: Rückmeldung nach „Prüfen“; .l-wort: Wörter der Symbolknöpfe im Kopf) lief bis 9i über
seinen 1-px-Kasten hinaus und machte die Seite breiter (PC immer 34 px, Handy nach „Prüfen“ 951 statt 390 px).
  B1  Seitenbreite gleich Fensterbreite bei 1366, 1920 und am Handy (390, Handy-Ansicht), als Gast und am PC, nach dem Laden
      und nach „Prüfen“ (erste Übung, ein Wert daneben); am Handy zoomt die Seite nicht heraus (innerWidth bleibt 390)
  B2  der Text für Screenreader ist noch da und unsichtbar: Rückmeldung nach „Prüfen“ in .nbrw-fb (Text, clip-path), Wörter im Kopf
  B3  keine Seitenfehler
exit 0 = LESER R18 OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
NB = "sets"
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
BREITE = "() => [document.documentElement.scrollWidth, innerWidth]"
SR = """() => { const fb = document.querySelector('.nbrw-task[data-task=t1] .nbrw-fb'), w = [...document.querySelectorAll('.l-kopf .l-wort')];
  const unsicht = e => { const s = getComputedStyle(e); return s.clipPath !== 'none' || s.clip !== 'auto' };
  return { fb: fb ? fb.textContent.trim().length : 0, fbUnsicht: !!fb && unsicht(fb), woerter: w.filter(e => e.textContent.trim()).length, wUnsicht: w.every(unsicht) } }"""
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); port = srv.server_address[1]
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    from playwright.sync_api import sync_playwright
    fehler = []; b1 = []; b2 = []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
        for host, wer in (("leser.test", "Gast"), ("127.0.0.1", "PC")):
            for wo, w, h in (("1366", 1366, 768), ("1920", 1920, 1080), ("Handy", 390, 844)):
                handy = w < 500
                ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE", is_mobile=handy, has_touch=handy)
                ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://leser.test", "http://127.0.0.1", "data:", "blob:")) else r.abort())
                pg = ctx.new_page(); pg.on("pageerror", lambda e, k=wer + " " + wo: fehler.append(k + ": " + str(e)[:160]))
                pg.goto("http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de#k1-uebung" % (host, port, tv, NB, v), wait_until="load"); pg.wait_for_timeout(2400)
                vor = pg.evaluate(BREITE)
                a = pg.evaluate("() => JSON.parse(atob(document.querySelector('.nbrw-task[data-task=t1]').getAttribute('data-a'))).f.map(x => x[1])")
                inp = pg.locator('.nbrw-task[data-task="t1"] input.nbrw-input')
                inp.nth(0).fill("%g" % (a[0] + 1))
                for i in range(1, min(inp.count(), len(a))): inp.nth(i).fill("%g" % a[i])
                pg.locator('.nbrw-task[data-task="t1"] .nbrw-check').first.click(); pg.wait_for_timeout(600)
                nach = pg.evaluate(BREITE); sr = pg.evaluate(SR); ctx.close()
                b1.append((vor == [w, w] and nach == [w, w], "%s %s: %d/%d → %d/%d" % (wer, wo, vor[0], vor[1], nach[0], nach[1])))
                b2.append((sr["fb"] > 0 and sr["fbUnsicht"] and (handy or (sr["woerter"] > 0 and sr["wUnsicht"])), "%s %s: Rückmeldung %d Zeichen%s, Kopf %d Wörter%s" % (
                    wer, wo, sr["fb"], "" if sr["fbUnsicht"] else " SICHTBAR", sr["woerter"], "" if sr["wUnsicht"] else " SICHTBAR")))
        b.close()
    row("B1", all(x[0] for x in b1), "Seitenbreite/Fenster, geladen → nach „Prüfen“: " + " · ".join(x[1] for x in b1))
    row("B2", all(x[0] for x in b2), " · ".join(x[1] for x in b2))
    row("B3", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("LESER R18 OK" if not fails else "LESER R18 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
