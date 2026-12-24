"""Notebooks v1.90 (21.12.2026, Werkstatt N) — „Einführung aktuell“: die Einführung (start-here) beschreibt den Leser von heute.
    python3 tests/regress/nb_einfuehrung_r1.py [--dist dist]
Gelesen wird im echten Leser (lesen.html über das Netz = Gast), Deutsch und Englisch, jede Seite.
  E1  keine veralteten Wörter im sichtbaren Text: Genauigkeit/Großzügig/Streng (en: How strictly/Generous/Strict/accuracy),
      „Darstellung“ (en: Display), digi-App/digi-Konto (en: digi app/digi account), „DigiChemJN“.
      Ausgenommen ist nur Abbildung 3.1 mit ihrem Text darüber (Sase entscheidet über die Abbildung).
  E2  Übungen 1, 4, 5, 6 gehen als Gast: die richtige Wahl ergibt „gelöst“, und kein Arbeitsauftrag verlangt einen Knopf, den Gäste
      nicht haben (Überspringen drücken, Darstellung öffnen, Knöpfe suchen)
  E3  Kapitel 3, 4 und 6 sagen, was ohne Konto gilt (kein Überspringen, keine Sperren, Ergebnis bis zum Neuladen)
  E4  Datensatz (Quellen und Lizenz): Version ab 1.90 · 2026-12, Stufen deutsch (Grundlagen/Mittel/Fortgeschritten), Schlagwörter
      ohne self-assessment/flipped classroom/onboarding
  E5  ML und Modellierung verlinken github.com/justSase/digichemjn (nicht github.com/digichemjn/digichemjn)
  E6  keine Seitenfehler
exit 0 = NB EINFUEHRUNG R1 OK."""
import sys, os, re, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
ALT = {"de": [r"Genauigkeit", r"Großzügig", r"\bStreng\b", r"Darstellung", r"digi-App", r"digi-Konto", r"DigiChemJN"],
       "en": [r"How strictly", r"Generous", r"\bStrict\b", r"\baccuracy\b", r"\bDisplay\b", r"digi app", r"digi account", r"DigiChemJN"]}
# sichtbarer Text einer Seite, ohne Abbildung 3.1 (Kapitel 3) und ohne den Text direkt darüber
TEXT = """(sid) => { const m = [...document.querySelectorAll('.l-seite')].find(e => e.getClientRects().length); if (!m) return '';
  const weg = [];
  if (sid === 'k3') { const a = m.querySelector('.l-abb, figure'); if (a) { weg.push(a); const p = a.previousElementSibling; if (p && !/^H[1-6]$/.test(p.tagName)) weg.push(p); } }
  const alt = weg.map(e => e.style.display); weg.forEach(e => e.style.display = 'none');
  const t = m.innerText; weg.forEach((e, i) => e.style.display = alt[i]); return t }"""
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); port = srv.server_address[1]
    def v(nb): return json.load(open(os.path.join(DIST, "inhalt", nb, "aktuell.json")))["v"]
    from playwright.sync_api import sync_playwright
    fehler = []; e1 = []; e2 = []; e3 = {}; e4 = {}; e5 = []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
        for lang in ("de", "en"):
            pg = b.new_page(viewport={"width": 1366, "height": 900}, locale="de-DE" if lang == "de" else "en-US")
            pg.on("pageerror", lambda e: fehler.append(str(e)[:160]))
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=start-here&v=%s&lang=%s#einf" % (port, tv, v("start-here"), lang), wait_until="load")
            pg.wait_for_timeout(2500)
            seiten = pg.evaluate("() => [...document.querySelectorAll('.l-seite')].map(e => e.id || e.dataset.seite)")
            for sid in seiten:
                pg.evaluate("(s) => __nbReader.geh(s)", sid); pg.wait_for_timeout(500)
                t = pg.evaluate(TEXT, sid)
                for mu in ALT[lang]:
                    for m in re.finditer(mu, t):
                        e1.append("%s/%s: „%s“" % (lang, sid, t[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")))
                if lang == "de":
                    if sid in ("k3", "k4", "k6"):
                        e3[sid] = bool(re.search(r"Ohne Konto", t)) and (sid != "k3" or "kein Überspringen" in t) and (sid != "k4" or "keine Sperren" in t) \
                                  and (sid != "k6" or "Neuladen" in t)
                    if sid == "quellen":
                        e4 = {"version": bool(re.search(r"\b1\.9\d · 2026-12\b", t)),   # nb191: ab v1.90 (Datum 2026-12)
                               "stufen": bool(re.search(r"\(K\d, (Grundlagen|Mittel|Fortgeschritten)\)", t)) and not re.search(r"\(K\d, (basic|intermediate|advanced)\)", t),
                              "schlag": not re.search(r"self-assessment|flipped classroom|onboarding", t)}
            if lang == "de":
                # E2: Übungen 1, 4, 5, 6 als Gast — Text ohne Knopf-Auftrag, richtige Wahl → gelöst
                for t_id, sid in (("t1", "k1"), ("t4", "k4"), ("t5", "k5"), ("t6", "k6")):
                    pg.evaluate("(s) => __nbReader.geh(s)", sid); pg.wait_for_timeout(500)
                    r = pg.evaluate("""(k) => { const t = document.querySelector('.nbrw-task[data-task=' + k + ']'); if (!t) return null;
                      const a = JSON.parse(atob(t.getAttribute('data-a'))); const box = t.closest('.l-karte') || t;
                      return { c: a.c, text: box.innerText } }""", t_id)
                    if not r or r["c"] is None:
                        e2.append((False, "%s: keine Auswahl-Aufgabe" % t_id)); continue
                    knopf = re.findall(r"Such die Knöpfe|Überspringen drückst|Öffne Darstellung|Öffne „Darstellung“|Was steht neben", r["text"])
                    pg.locator(".nbrw-task[data-task=%s] input[type=radio]" % t_id).nth(r["c"]).check()
                    pg.locator(".nbrw-task[data-task=%s] .nbrw-check" % t_id).first.click(); pg.wait_for_timeout(400)
                    st = pg.evaluate("(k) => document.querySelector('.nbrw-task[data-task=' + k + ']').getAttribute('data-st')", t_id)
                    e2.append((st == "solved" and not knopf, "%s: %s%s" % (t_id, st, (", verlangt: " + ", ".join(knopf)) if knopf else "")))
            pg.close()
        for nb in ("ml-llm-ai", "intro-modeling"):
            if not os.path.isdir(os.path.join(DIST, "inhalt", nb)):
                e5.append((False, "%s fehlt in dist" % nb)); continue
            h = open(os.path.join(DIST, "inhalt", nb, v(nb), "lesefassung.de.html"), encoding="utf-8").read()
            e5.append(("github.com/digichemjn/digichemjn" not in h and "github.com/justSase/digichemjn" in h,
                        "%s: alt %d, neu %d" % (nb, h.count("github.com/digichemjn/digichemjn"), h.count("github.com/justSase/digichemjn"))))
        b.close()
    row("E1", not e1, "%d veraltete Stellen %s" % (len(e1), e1[:6]))
    row("E2", all(x[0] for x in e2) and len(e2) == 4, " · ".join(x[1] for x in e2))
    row("E3", e3 and all(e3.values()), "ohne Konto beschrieben: %s" % e3)
    row("E4", e4 and all(e4.values()), str(e4))
    row("E5", all(x[0] for x in e5), " · ".join(x[1] for x in e5))
    row("E6", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB EINFUEHRUNG R1 OK" if not fails else "NB EINFUEHRUNG R1 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
