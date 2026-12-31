"""Notebooks v1.92 (22.12.2026, Werkstatt N) — ALLE MUSTERLÖSUNGEN BESTEHEN DIE STRENGE PRÜFUNG (Leser, als Gast, de und en).
    python3 tests/regress/nb_musterloesung_r1.py [--dist dist] [--nb start-here,sets,…]
Für jede Rechenaufgabe aller Notebooks in dist/inhalt: alle Hinweise öffnen, „Lösung zeigen“, dann prüfen mit
  L   genau dem Wert, den die Lösung zeigt (so tippt ihn jemand ab)                 → muss zählen
  X   dem vollen Wert der Aufgabe (alle Stellen)                                    → muss zählen
  R2  dem Wert auf zwei Nachkommastellen gerundet (die Regel im Text: „meist zwei“) → muss zählen, wenn die Aufgabe ±0,005 oder mehr erlaubt
  LAB die Lösungszeile im Jupyter-Lab (_loesung_wert: vier Stellen, Nullen weg) → nach derselben Regel gerechnet, muss zählen
Gemessen wird die Rückmeldung der Prüfung (zählt/zählt nicht), nicht der gemerkte Stand. Eine Zeile je Aufgabe, die nicht passt.
exit 0 = NB MUSTERLÖSUNG R1 OK."""
import sys, os, re, json, glob, base64, threading, functools, http.server, socketserver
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
AUFG = """() => [...document.querySelectorAll('.nbrw-task')].map(t => { const s = t.closest('section[id]'); let a = null;
  try { a = JSON.parse(atob(t.getAttribute('data-a'))) } catch (e) {}
  return {k: t.getAttribute('data-task'), sec: s ? s.id : '', a: a} }).filter(x => x.a && x.a.f)"""
FB = """k => { const t = document.querySelector('.nbrw-task[data-task="' + k + '"]'); const fb = t.querySelector('.nbrw-fb');
  return fb ? fb.getAttribute('data-ok') : null }"""
LOES = """k => { const t = document.querySelector('.nbrw-task[data-task="' + k + '"]'); const s = t.querySelector('.l-loesung');
  return s && !s.hidden ? s.querySelector('b').innerText.trim() : null }"""
def r2(x):
    return "%.2f" % x
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    port = serve().server_address[1]
    nids = A[A.index("--nb") + 1].split(",") if "--nb" in A else sorted(os.listdir(os.path.join(DIST, "inhalt")))
    from playwright.sync_api import sync_playwright
    fehler, schlecht, n_aufg, n_pr = [], [], 0, 0
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        for nid in nids:
            akt = os.path.join(DIST, "inhalt", nid, "aktuell.json")
            if not os.path.exists(akt): continue
            v = json.load(open(akt))["v"]
            for lang in ("de", "en"):
                pg = b.new_page(viewport={"width": 1366, "height": 900}); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
                pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (port, tv, nid, v, lang)); pg.wait_for_timeout(2500)
                liste = pg.evaluate(AUFG)
                for t in liste:
                    if lang == "de": n_aufg += 1
                    m = re.match(r"l-%s-(.+)-(uebung|code|text)$" % re.escape(nid), t["sec"])
                    if not m: schlecht.append("%s %s: Abschnitt %r unbekannt" % (nid, t["k"], t["sec"])); continue
                    pg.evaluate("([s, a]) => __nbReader.geh(s, a)", [m.group(1), m.group(2)]); pg.wait_for_timeout(250)
                    q = '.nbrw-task[data-task="%s"]' % t["k"]
                    for _ in range(8):
                        if pg.locator(q + " .nbrw-solbtn").count(): break
                        pg.locator(q + " .nbrw-hintbtn").first.click(); pg.wait_for_timeout(150)
                    pg.locator(q + " .nbrw-solbtn").first.click(); pg.wait_for_timeout(200)
                    ltxt = pg.evaluate(LOES, t["k"]) or ""
                    F = t["a"]["f"]; inp = pg.locator(q + " input.nbrw-input")
                    # Lösungstext: „Die Lösung ist: a = 1,23 und b = 4“ → Werte je Feld in Reihenfolge
                    werte_l = re.findall(r"=\s*([−\-]?\d(?:[\d.,\u202f]*\d)?)", ltxt)
                    varianten = [("L", werte_l if len(werte_l) == len(F) else None),
                                 ("X", [repr(float(x[1])) if lang == "en" else repr(float(x[1])).replace(".", ",") for x in F])]
                    if all((x[2] if x[2] is not None else 0.005) >= 0.005 - 1e-12 for x in F):
                        varianten.append(("R2", [r2(x[1]) if lang == "en" else r2(x[1]).replace(".", ",") for x in F]))
                    if lang == "de":
                        for x in F:
                            lab = ("%.4f" % float(x[1])).rstrip("0").rstrip(".") if isinstance(x[1], float) else str(x[1])
                            d = len(lab.split(".")[1]) if "." in lab else 0; tl = x[2] if x[2] is not None else 0.005
                            if abs(float(lab) - x[1]) > min(tl, 0.5 * 10 ** -d + 1e-9 * max(1, abs(x[1]))) + 1e-12:
                                schlecht.append("%s %s LAB: Lösungszeile %s zählt nicht (Soll %s, Toleranz %s)" % (nid, t["k"], lab, x[1], tl))
                    for name, werte in varianten:
                        if werte is None:
                            schlecht.append("%s %s %s: Lösung nicht lesbar %r" % (nid, t["k"], lang, ltxt[:80])); continue
                        for i, w in enumerate(werte): inp.nth(i).fill(w)
                        pg.locator(q + " .nbrw-check").first.click(); pg.wait_for_timeout(200); n_pr += 1
                        if pg.evaluate(FB, t["k"]) != "1":
                            schlecht.append("%s %s %s %s: %s zählt nicht (Soll %s, Toleranz %s)" % (nid, t["k"], lang, name, werte,
                                            [x[1] for x in F], [x[2] for x in F]))
                pg.close()
        b.close()
    for s in schlecht: print("     · " + s)
    row("M1", n_aufg > 0 and not schlecht, "%d Rechenaufgaben in %d Notebooks, %d Prüfungen, %d passen nicht" % (n_aufg, len(nids), n_pr, len(schlecht)))
    row("M2", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB MUSTERLÖSUNG R1 OK" if not fails else "NB MUSTERLÖSUNG R1 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
