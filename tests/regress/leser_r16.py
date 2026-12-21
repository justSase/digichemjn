"""Stufe 9g.1 (20.12.2026, Werkstatt N) — die Zeile „Fortschritt und Kurse mit Konto ›“ im Inhalt (Gast):
    python3 tests/regress/leser_r16.py [--dist dist]
Gast = lesen.html allein über das Netz (der Test nimmt den Namen leser.test → 127.0.0.1).
  Q1  einzeilig: am PC 1366 und 1920 (Leiste) und am Handy (Inhalt offen) steht die Zeile in einer Zeile, sichtbar und nicht verdeckt;
      passt der lange Text nicht, steht der kurze „Mit Konto: Fortschritt ›“; auf Englisch genauso
  Q2  nichts bleibt darunter: ist die Leiste ganz nach unten gerollt, liegt der letzte Eintrag des Inhalts ganz über der Zeile, und jedes
      Kapitel lässt sich ganz über die Zeile rollen (1366)
  Q3  keine Seitenfehler
exit 0 = LESER R16 OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
NB = "sets"
LANG = {"de": ("Fortschritt und Kurse mit Konto \u203a", "Mit Konto: Fortschritt \u203a"), "en": ("Progress and courses with an account \u203a", "With an account: progress \u203a")}
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
ZEILE = """() => { const a = document.querySelector('.l-inhalt .l-gast-hin a'); if (!a) return { da: false };
  const r = a.getBoundingClientRect(), e = document.elementFromPoint(r.left + Math.min(20, r.width / 2), r.top + r.height / 2);
  return { da: true, zeilen: a.getClientRects().length, text: a.textContent.trim(), sicht: r.width > 0 && r.top >= 0 && r.bottom <= innerHeight && r.right <= innerWidth,
    frei: !!e && (e === a || a.contains(e) || e === a.closest('.l-gast-hin')) } }"""
UNTEN = """() => { const nav = document.querySelector('.l-inhalt'), fu = nav && nav.querySelector('.l-gast-fuss'); if (!fu) return null;
  const einträge = [...nav.querySelectorAll('.l-toc-a')]; const frei = [];
  einträge.forEach(b => { b.scrollIntoView({ block: 'end' }); const rb = b.getBoundingClientRect(), rf = fu.getBoundingClientRect(); frei.push(rb.bottom <= rf.top + 1) });
  nav.scrollTop = nav.scrollHeight; const l = einträge[einträge.length - 1].getBoundingClientRect(), f = fu.getBoundingClientRect();
  return { n: einträge.length, frei: frei.filter(x => x).length, letzt: Math.round(f.top - l.bottom), rollt: nav.scrollHeight > nav.clientHeight } }"""
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); port = srv.server_address[1]
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    def url(lang, hsh=""): return "http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s%s" % (port, tv, NB, v, lang, hsh)
    from playwright.sync_api import sync_playwright
    fehler = []; q1 = []; q2 = None
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
        for lang in ("de", "en"):
            for wo, w, h in (("1366", 1366, 768), ("1920", 1920, 1080), ("Handy", 390, 844)):
                handy = w < 500
                ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE" if lang == "de" else "en-US", color_scheme="dark", is_mobile=handy, has_touch=handy)
                ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://leser.test", "data:", "blob:")) else r.abort())
                pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(str(e)[:160])); pg.goto(url(lang, "#k1"), wait_until="load"); pg.wait_for_timeout(2400)
                if handy: pg.evaluate("() => { const g = [...document.querySelectorAll('.l-unten button')].find(x => x.getAttribute('aria-label') || x.textContent); const b = [...document.querySelectorAll('.l-unten button')][0]; b && b.click() }"); pg.wait_for_timeout(700)
                z = pg.evaluate(ZEILE)
                ok = z["da"] and z["zeilen"] == 1 and z["sicht"] and z["frei"] and z["text"] in LANG[lang]
                q1.append((ok, "%s %s: %s Zeile(n), „%s“%s%s" % (lang, wo, z.get("zeilen"), z.get("text"), "" if z.get("sicht") else ", nicht sichtbar", "" if z.get("frei") else ", verdeckt")))
                if lang == "de" and wo == "1366": q2 = pg.evaluate(UNTEN)
                ctx.close()
        b.close()
    row("Q1", all(x[0] for x in q1), " · ".join(x[1] for x in q1))
    row("Q2", bool(q2) and q2["rollt"] and q2["frei"] == q2["n"] and q2["letzt"] >= 0,
        "1366: %s" % ("keine Zeile" if not q2 else "%d von %d Einträgen ganz über der Zeile rollbar, letzter Eintrag %d px über der Zeile" % (q2["frei"], q2["n"], q2["letzt"])))
    row("Q3", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("LESER R16 OK" if not fails else "LESER R16 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
