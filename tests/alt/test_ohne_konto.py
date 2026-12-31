"""P0 (19.11.2026, Sase) — DIE VORLAGE OHNE KONTO UND OHNE PRIVATE ADRESSE.

    python3 tests/test_ohne_konto.py            # nach: python3 toolkit/build/notebook.py vorlage

Die Notebooks haben kein eigenes Konto mehr (Konten gibt es in der digi-App), die private
E-Mail-Adresse steht nirgends, und es gibt keine Feedback-Zeile (Nachtrag Sase 19.11.: Rückmeldungen
laufen über die Vorschläge). Gemessen wird
  Q   im Quelltext: keine E-Mail-Adresse in vorlage/, complex/, modeling/ und toolkit/ (Kapitel, Übersetzungen, Bauteile)
  L   in der gebauten Lesefassung im Browser (dist/, Hülle + Inhaltspaket der Vorlage, ein eigener kleiner
      Server): kein Anmelde-Block auf dem Cover, kein 👤-Knopf in der Werkzeugspalte, kein Eingabefeld für
      Passwort/Konto-Code, kein „Log in“/„New account“ zu sehen, keine Adresse und kein mailto: im Text,
      kein ✉-Knopf, keine Feedback-Zeile (auch nicht im ⚙); 0 Seitenfehler — in en und de.
Exit 0 = OHNE KONTO OK."""
import os, re, sys, json, threading, http.server, functools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[a-z]{2,}")
bad = []
def row(name, ok, info=""):
    info = MAIL.sub("<Adresse>", str(info))[:90] if info != "" else ""      # nie eine Adresse ausgeben (erst ersetzen, dann kürzen)
    print(("  OK   " if ok else "  ROT  ") + name + ("  [%s]" % info if info else ""))
    if not ok: bad.append(name)

# Q — Quelltext
treffer = []
for d in ("vorlage", "complex", "modeling", "toolkit"):
    for dp, dn, fn in os.walk(os.path.join(ROOT, d)):
        for f in fn:
            if f.endswith((".py", ".txt", ".js", ".css", ".md", ".html")):
                p = os.path.join(dp, f)
                s = open(p, encoding="utf-8", errors="replace").read()
                n = [m for m in MAIL.findall(s) if not m.startswith("np.")]
                if n: treffer.append("%s (%d)" % (os.path.relpath(p, ROOT), len(n)))
row("Q1 keine E-Mail-Adresse im Quelltext der Vorlage/Notebooks/Toolkit", not treffer, ", ".join(treffer[:6]))
nbc = [os.path.relpath(os.path.join(dp, f), ROOT) for d in ("vorlage", "complex", "modeling") for dp, dn, fn in os.walk(os.path.join(ROOT, d))
       for f in fn if f.endswith((".py", ".txt")) and "nbcontact" in open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()]
row("Q2 keine Kontaktzeile (nbcontact) in den Kapiteln", not nbc, ", ".join(nbc))

# L — die gebaute Lesefassung im Browser
DIST = os.path.join(ROOT, "dist")
akt = os.path.join(DIST, "inhalt", "vorlage", "aktuell.json")
if not os.path.exists(akt):
    row("L0 gebaute Lesefassung der Vorlage in dist/", False, "BAD fehlt — zuerst: python3 toolkit/build/notebook.py vorlage")
else:
    v = json.load(open(akt))
    v = v.get("v") or v.get("version") if isinstance(v, dict) else v
    meta = json.load(open(os.path.join(DIST, "inhalt", "vorlage", str(v), "meta.json")))
    tk = meta["toolkit"]
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=DIST)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/huelle/%s/lesen.html?nb=vorlage&v=%s" % (srv.server_address[1], tk, v)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for lang in ("en", "de"):
            pg = b.new_page(viewport={"width": 1400, "height": 900}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
            pg.goto(url + "&lang=" + lang); pg.wait_for_timeout(3500)
            d = pg.evaluate("""() => {
              const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
              const root = document.querySelector('.nbrw') || document.body;
              const txt = root.innerText || '';
              return {
                cover: !!document.querySelector('.nbrw-cover, [data-kind=cover]'),
                acctBox: [...document.querySelectorAll('details.nbrw-acct, .nbacct, .nbacct-fold')].length,
                acctTool: [...document.querySelectorAll('.nbrw-tool[data-act=acct]')].length,
                tools: [...document.querySelectorAll('.nbrw-tool')].map(b => b.getAttribute('data-act')),
                pwFields: [...document.querySelectorAll('input[type=password]')].filter(vis).length,
                login: /(^|\\n)\\s*(Log in|New account|Sign in|Anmelden|Neues Konto)\\b/.test(txt),
                mailto: document.querySelectorAll('a[href^="mailto:"]').length,
                mail: (txt.match(/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\\.[A-Za-z0-9-]+)*\\.[a-z]{2,}/g) || []).length };
            }""")
            T = "L %s: " % lang
            row(T + "Lesefassung mit Cover geladen", d["cover"], d["tools"])
            row(T + "kein Anmelde-Block (Cover/Fenster)", d["acctBox"] == 0, d["acctBox"])
            row(T + "kein 👤- und kein ✉-Knopf in der Werkzeugspalte", d["tools"] == ["kbd", "gear", "mode"], d["tools"])
            row(T + "kein Passwort-Feld", d["pwFields"] == 0, d["pwFields"])
            row(T + "kein „Log in / New account“ zu sehen", not d["login"])
            row(T + "keine Adresse, kein mailto: im Text", d["mail"] == 0 and d["mailto"] == 0, (d["mail"], d["mailto"]))
            # ⚙ öffnet seine Schublade (über die Schnittstelle des Fensters: auf dem Cover ist die Werkzeugspalte noch zu)
            t = pg.evaluate("""() => { const r = Object.values(window.__nbReaders || {})[0]; if (!r || !r.drawer) return null;
                                       r.drawer('gear'); const d = document.querySelector('.nbrw-drawer'); const t = d ? d.textContent : '';
                                       r.drawer(''); return t; }""")
            nfb = pg.evaluate("() => document.querySelectorAll('.nbfb, .nbfb-note, .pg-fb').length")
            row(T + "keine Feedback-Zeile (⚙ und Seite)", t is not None and len(t) > 10 and "Feedback" not in t and not MAIL.search(t) and nfb == 0,
                "BAD keine ⚙-Schublade" if t is None else "Feedback im ⚙: %s · Elemente: %d" % ("Feedback" in t, nfb))
            row(T + "keine Seitenfehler", not errs, errs[:2])
            pg.close()
        b.close()
    srv.shutdown()
print("\n" + ("OHNE KONTO OK" if not bad else "ROT: " + str(len(bad))))
sys.exit(1 if bad else 0)
