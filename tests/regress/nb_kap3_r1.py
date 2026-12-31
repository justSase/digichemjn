"""Notebooks v1.92 (22.12.2026, Werkstatt N) — WÖRTER IN DER ABLESUNG SIND ZU SEHEN, ACHSENZAHLEN FREI (Mengen, Abbildung 2.1; Leser, Gast).
    python3 tests/regress/nb_kap3_r1.py [--dist dist]
  K4  keine Achsenzahl liegt über einer Beschriftung (Einführung, Abbildung 2.1), 1366 und Handy 390
  K5  keine Seitenfehler
  K6  eine Wort-Kachel der Ablesung ist zu sehen (kein clip-path, Breite > 20 px, oben im Bild), 1366 und Handy — vorher machte die
      Screenreader-Regel für .l-wort alle Wort-Kacheln der Ablesung unsichtbar (Mengen, Abbildung 2.1)
(n2, 27.12.2026: K1 bis K3 prüften Text und Abbildung des alten Kapitels 3 der Einführung, die es nicht mehr gibt.)
exit 0 = NB KAP3 R1 OK."""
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
SEITE = "() => [...document.querySelectorAll('.l-seite')].find(e => e.getClientRects().length)"
UEBER = r"""() => { const s = (%s)(); const svg = s.querySelector('figure.l-abb svg.l-plot'); if (!svg) return null;
  const T = [...svg.querySelectorAll('text')].filter(t => t.textContent.trim()).map(t => { const r = t.getBoundingClientRect(); return {s: t.textContent.trim(), l: r.left, r: r.right, o: r.top, u: r.bottom} });
  const zahl = x => /^[−\-]?\d+([,.]\d+)?$/.test(x.s), Z = T.filter(zahl), B = T.filter(x => !zahl(x)), schnitt = [];
  Z.forEach(z => B.forEach(b => { const w = Math.min(z.r, b.r) - Math.max(z.l, b.l), h = Math.min(z.u, b.u) - Math.max(z.o, b.o); if (w > 0.5 && h > 0.5) schnitt.push(z.s + '×' + b.s.slice(0, 20) + ' ' + h.toFixed(1) + 'px') }));
  return {zahlen: Z.length, beschriftungen: B.map(b => b.s.slice(0, 24)), schnitt: schnitt} }""" % SEITE
KACHEL = """() => { const s = (%s)(); const k = s.querySelector('figure.l-abb .l-ablesen .l-zahl.l-wort'); if (!k) return null;
  k.scrollIntoView({block: 'center'}); const r = k.getBoundingClientRect(), cs = getComputedStyle(k), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  return {text: k.innerText.replace(/\\s+/g, ' ').trim(), breite: Math.round(r.width), clip: cs.clipPath, oben: !!(e && k.contains(e))} }""" % SEITE
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    port = serve().server_address[1]
    from playwright.sync_api import sync_playwright
    fehler, k4, k6 = [], {}, {}
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        def seite(nb, sid, w, h):
            hy = w < 500
            c = b.new_context(viewport={"width": w, "height": h}, is_mobile=hy, has_touch=hy, device_scale_factor=2 if hy else 1)
            pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (port, tv, nb, json.load(open(os.path.join(DIST, "inhalt", nb, "aktuell.json")))["v"])); pg.wait_for_timeout(2500)
            pg.evaluate("s => __nbReader.geh(s, 'abbildung')", sid); pg.wait_for_timeout(600); return c, pg
        for wo, w, h in (("1366", 1366, 900), ("Handy", 390, 844)):
            c, pg = seite("start-here", "k2", w, h); k4[wo] = pg.evaluate(UEBER); c.close(); c, pg = seite("sets", "k2", w, h); k6[wo] = pg.evaluate(KACHEL); c.close()
        b.close()
    row("K4", all(x and x["zahlen"] >= 3 and x["beschriftungen"] and not x["schnitt"] for x in k4.values()),
        " | ".join("%s: %s Zahlen, Beschriftungen %s, Überschneidungen %s" % (wo, x and x["zahlen"], x and x["beschriftungen"], x and x["schnitt"]) for wo, x in k4.items()))
    row("K6", all(x and x["clip"] == "none" and x["breite"] > 20 and x["oben"] for x in k6.values()), k6)
    row("K5", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB KAP3 R1 OK" if not fails else "NB KAP3 R1 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
