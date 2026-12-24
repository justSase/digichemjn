"""Notebooks v1.92 (22.12.2026, Werkstatt N) — EINFÜHRUNG KAP. 3 UND ABBILDUNG 3.1 ZEIGEN DIE STRENGE PRÜFUNG (Leser, Gast).
    python3 tests/regress/nb_kap3_r1.py [--dist dist]
  K1  Kap. 3 erklärt die Regel: Absatz „Wie streng geprüft wird“ / „How the check works“ mit Rundung, ohne Richtung, drei Versuche
  K2  Abbildung 3.1 heißt „Ein schmales Band, ein Ergebnis“ / „One narrow band, one result“; die Ablesung hat „zählt als richtig“
      (en „counts as right“) und keine drei Stufen mehr (kein „Großzügig“/„Streng“)
  K3  der Regler, jede Stufe: „ja“ genau dann, wenn die Eingabe höchstens 0,005 vom Ergebnis liegt; „nein“ auf beiden Seiten
  K4  keine Achsenzahl liegt über einer Beschriftung (Rechtecke der Texte im Bild schneiden sich nicht), 1366 und Handy 390
  K5  keine Seitenfehler
  K6  die Kachel „zählt als richtig“ ist zu sehen (kein clip-path, Breite > 20 px, oben im Bild), 1366 und Handy — vorher machte die
      Screenreader-Regel für .l-wort alle Wort-Kacheln der Ablesung unsichtbar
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
ABB = """() => { const s = (%s)(); const f = s.querySelector('figure.l-abb'); if (!f) return null;
  return {titel: f.querySelector('.l-abb-t').innerText.trim(), ablesen: f.querySelector('.l-ablesen') ? f.querySelector('.l-ablesen').innerText.replace(/\\s+/g, ' ').trim() : '',
          text: s.innerText} }""" % SEITE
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
    port = serve().server_address[1]; v = json.load(open(os.path.join(DIST, "inhalt", "start-here", "aktuell.json")))["v"]
    from playwright.sync_api import sync_playwright
    fehler, k1, k2, k3, k4, k6 = [], {}, {}, {}, {}, {}
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        def seite(lang, w=1366, h=900):
            hy = w < 500
            c = b.new_context(viewport={"width": w, "height": h}, is_mobile=hy, has_touch=hy, device_scale_factor=2 if hy else 1)
            pg = c.new_page(); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=start-here&v=%s&lang=%s" % (port, tv, v, lang)); pg.wait_for_timeout(2500)
            pg.evaluate("() => __nbReader.geh('k3')"); pg.wait_for_timeout(600); return c, pg
        for lang in ("de", "en"):
            c, pg = seite(lang); a = pg.evaluate(ABB) or {}
            t = a.get("text", "")
            if lang == "de":
                k1[lang] = bool(re.search(r"Wie streng geprüft wird.*?richtig gerundet.*?nie, ob du zu hoch oder zu niedrig.*?drei falschen Versuchen", t, re.S))
                k2[lang] = (a.get("titel") == "Ein schmales Band, ein Ergebnis" and "zählt als richtig" in a.get("ablesen", "")
                            and not re.search(r"Großzügig|Streng\b", a.get("ablesen", "")), a.get("titel"), a.get("ablesen"))
            else:
                k1[lang] = bool(re.search(r"How the check works.*?rounded.*?too high or too low.*?three wrong tries", t, re.S))
                k2[lang] = (a.get("titel") == "One narrow band, one result" and "counts as right" in a.get("ablesen", "")
                            and not re.search(r"Generous|Strict\b", a.get("ablesen", "")), a.get("titel"), a.get("ablesen"))
            if lang == "de":
                REG = """(x) => { const s = (%s)(); const r = s.querySelector('figure.l-abb input[type=range]'); if (!r) return null; if (x === null) return [+r.min, +r.max, +r.step || 1, +r.value];
                  r.value = String(x); r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})); return +r.value }""" % SEITE
                g = pg.evaluate(REG, None)
                if g:
                    mn, mx, st, _ = g; i = mn
                    while i <= mx + 1e-9:
                        pg.evaluate(REG, i); pg.wait_for_timeout(200); k3[i] = (pg.evaluate(ABB) or {}).get("ablesen", ""); i += st
            c.close()
        for wo, w, h in (("1366", 1366, 900), ("Handy", 390, 844)):
            c, pg = seite("de", w, h); k4[wo] = pg.evaluate(UEBER); k6[wo] = pg.evaluate(KACHEL); c.close()
        b.close()
    row("K1", all(k1.values()) and len(k1) == 2, k1)
    row("K2", all(x[0] for x in k2.values()) and len(k2) == 2, " | ".join("%s: %s · %s" % (l, x[1], x[2]) for l, x in k2.items()))
    def stufe(txt):
        m = re.match(r"([−\-]?\d+(?:[,.]\d+)?) deine Eingabe ([−\-]?\d+(?:[,.]\d+)?) Ergebnis (ja|nein) zählt als richtig", txt)
        return (float(m.group(1).replace(",", ".").replace("−", "-")), float(m.group(2).replace(",", ".").replace("−", "-")), m.group(3) == "ja") if m else None
    st3 = [stufe(x) for x in k3.values()]
    ok3 = bool(st3) and all(st3) and all(z[2] == (abs(z[0] - z[1]) <= 0.005 + 1e-9) for z in st3) \
          and any(z[2] for z in st3) and any(not z[2] and z[0] < z[1] for z in st3) and any(not z[2] and z[0] > z[1] for z in st3)
    row("K3", ok3, " · ".join("%s→%s" % (("%.2f" % z[0]) if z else "?", ("ja" if z[2] else "nein") if z else "?") for z in st3) or "kein Regler / alte Ablesung")
    row("K4", all(x and x["zahlen"] >= 3 and x["beschriftungen"] and not x["schnitt"] for x in k4.values()),
        " | ".join("%s: %s Zahlen, Beschriftungen %s, Überschneidungen %s" % (wo, x and x["zahlen"], x and x["beschriftungen"], x and x["schnitt"]) for wo, x in k4.items()))
    row("K6", all(x and x["clip"] == "none" and x["breite"] > 20 and x["oben"] for x in k6.values()), k6)
    row("K5", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB KAP3 R1 OK" if not fails else "NB KAP3 R1 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
