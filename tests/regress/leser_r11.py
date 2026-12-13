"""Runde 11 (12.12.2026, Werkstatt N; Sase 06:34) — stufe6-leser: am Handy ist das Inhaltsverzeichnis ein Seitenpanel im Leser, mit einem
kleinen Griff am linken Rand. Ein Test je Punkt; der Leser aus dist/ in einer kleinen Ersatz-App (gleiche Herkunft, nur im Test):
    python3 tests/regress/leser_r11.py [--dist dist] [--nb vorlage]
  U1  Handy: Griff am linken Rand (Tippfläche ≥ 16 × 44 px; Runde 12: 16 px, damit er keinen Text deckt), das Panel ist zu (außerhalb des Bildes, nicht sichtbar)
  U2  Tippen auf den Griff öffnet das Panel (links bündig, höchstens 90 % breit, deckend, mit Kapiteln, Schleier dahinter);
      ein Tipp auf den Schleier schließt es; an die App gehen {digiInhalt:'auf'} und {digiInhalt:'zu'}
  U3  Wischen: vom linken Rand nach rechts öffnet, auf dem Panel nach links schließt
  U4  Ein Eintrag (Fazit und Glossar) schließt das Panel und öffnet die Seite
  U5  Esc schließt das Panel
  U6  App → Leser: {digiLeserZu:true} schließt das offene Panel; {digiLeserOeffne:'inhalt'} tut nichts mehr (Stufe 7: der Griff reicht)
  U7  „‹ Schreibtisch“ steht am Handy oben im Panel (mit {zurueck:'schreibtisch'}); ein Tipp schickt {digiZurueck:'schreibtisch'}
  U8  Blätter am Handy (Suche) blenden unten nicht aus: kein mask-image, nichts schimmert durch
  U9  PC (1366): kein Griff, das Inhaltsverzeichnis steht wie bisher links (Schutz)
  U10 keine Seitenfehler (Schutz)
exit 0 = LESER R11 OK."""
import sys, os, json, glob, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
NB = A[A.index("--nb") + 1] if "--nb" in A else "vorlage"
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
APP = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>App (Test)</title>
<style>html,body{margin:0;height:100%%;overflow:hidden}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style><iframe class="lesen" src="%s"></iframe>
<script>window.__m=[];addEventListener('message',e=>window.__m.push(e.data));function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
ZUST = r"""() => { const n = document.querySelector('.l-inhalt'), g = document.querySelector('.l-inhalt-griff'), s = document.querySelector('.l-inhalt-schleier');
  const r = n.getBoundingClientRect(), cs = getComputedStyle(n), gr = g ? g.getBoundingClientRect() : null;
  return {auf: document.querySelector('.nbrw.l-app').hasAttribute('data-l-inhalt-auf'), links: Math.round(r.left), rechts: Math.round(r.right), sichtbar: cs.visibility === 'visible' && r.right > 0,
    bg: cs.backgroundColor, kapitel: n.querySelectorAll('.l-toc-a').length, griff: gr && getComputedStyle(g).display !== 'none' ? [Math.round(gr.left), Math.round(gr.width), Math.round(gr.height)] : null,
    expanded: g ? g.getAttribute('aria-expanded') : null, schleier: s ? getComputedStyle(s).opacity : null, blatt: !!document.querySelector('.l-blatt'), seite: __nbReader.seite()} }"""
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    srv = serve(); base = "http://127.0.0.1:%d" % srv.server_address[1]
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    lesen = "%s/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (base, tv, NB, v)
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(**({"executable_path": CHROME} if CHROME else {}))
        def oeffnen(w, h, handy=True, msg=None):
            ctx = b.new_context(viewport={"width": w, "height": h}, locale="de-DE", color_scheme="dark", is_mobile=handy, has_touch=handy)
            def gate(route):
                u = route.request.url
                if u.startswith(base + "/_app.html"): return route.fulfill(status=200, content_type="text/html", body=APP % lesen)
                if u.startswith(base + "/") or u.startswith(("data:", "blob:")): return route.continue_()
                return route.abort()
            ctx.route("**/*", gate)
            pg = ctx.new_page(); pg.on("pageerror", lambda e: fehler.append(str(e)[:160])); pg.goto(base + "/_app.html"); f = None
            for _ in range(120):
                f = next((x for x in pg.frames if "lesen.html" in x.url), None)
                if f and f.evaluate("() => !!document.querySelector('.l-app[data-bereit]')"): break
                pg.wait_for_timeout(250)
            pg.evaluate("m => an(m)", msg or {"digiKopfApp": True}); pg.wait_for_timeout(600); return ctx, pg, f
        def z(f): return f.evaluate(ZUST)
        def nachrichten(pg, k): return [m.get(k) for m in pg.evaluate("() => window.__m") if isinstance(m, dict) and k in m]
        def wisch(pg, x0, x1, y=420):
            c = pg.context.new_cdp_session(pg)
            for typ, x in (("touchStart", x0), ("touchMove", (x0 + x1) / 2), ("touchMove", x1), ("touchEnd", None)):
                c.send("Input.dispatchTouchEvent", {"type": typ, "touchPoints": [] if x is None else [{"x": x, "y": y}]}); pg.wait_for_timeout(30)
            pg.wait_for_timeout(450)
        ctx, pg, f = oeffnen(390, 844)
        z0 = z(f)
        row("U1", bool(z0["griff"]) and z0["griff"][0] <= 2 and z0["griff"][1] >= 16 and z0["griff"][2] >= 44 and not z0["auf"] and not z0["sichtbar"] and z0["expanded"] == "false",
            {"Griff (links, breit, hoch)": z0["griff"], "Panel sichtbar": z0["sichtbar"], "aria-expanded": z0["expanded"]})
        if z0["griff"]: f.click(".l-inhalt-griff"); pg.wait_for_timeout(450)
        z1 = z(f)
        pg.mouse.click(375, 420); pg.wait_for_timeout(450)
        z2 = z(f); m2 = nachrichten(pg, "digiInhalt")
        deckend = z1["bg"].startswith("rgb(") or z1["bg"].endswith(", 1)")
        row("U2", z1["auf"] and z1["links"] == 0 and z1["rechts"] <= 0.9 * 390 and z1["sichtbar"] and deckend and z1["kapitel"] >= 3 and z1["schleier"] == "1" and z1["expanded"] == "true"
            and not z2["auf"] and not z2["sichtbar"] and m2[:2] == ["auf", "zu"],
            {"offen": [z1["auf"], z1["links"], z1["rechts"], z1["kapitel"], z1["bg"]], "nach Tipp daneben": z2["auf"], "an die App": m2[:3]})
        wisch(pg, 6, 220); z3 = z(f); wisch(pg, 260, 30); z4 = z(f)
        row("U3", z3["auf"] and not z4["auf"], {"nach rechts gewischt": z3["auf"], "nach links gewischt": z4["auf"]})
        f.evaluate("() => document.querySelector('.l-inhalt-griff') && document.querySelector('.l-inhalt-griff').click()"); pg.wait_for_timeout(400)
        zv = z(f)
        hat = f.evaluate("() => { const b = [...document.querySelectorAll('.l-inhalt .l-toc-a')].find(x => /Fazit/.test(x.innerText)); if (b) { b.click(); return true } return false }"); pg.wait_for_timeout(500)
        z5 = z(f)
        row("U4", zv["auf"] and hat and not z5["auf"] and z5["seite"] == "fazit", {"Panel vorher offen": zv["auf"], "Eintrag": hat, "Panel danach offen": z5["auf"], "Seite": z5["seite"]})
        f.evaluate("() => document.querySelector('.l-inhalt-griff') && document.querySelector('.l-inhalt-griff').click()"); pg.wait_for_timeout(400)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400); z6 = z(f)
        row("U5", not z6["auf"] and (z0["griff"] is not None), {"nach Esc offen": z6["auf"]})
        pg.evaluate("() => an({digiLeserOeffne: 'inhalt'})"); pg.wait_for_timeout(450); z6b = z(f)
        f.click(".l-inhalt-griff"); pg.wait_for_timeout(450); z7 = z(f)
        pg.evaluate("() => an({digiLeserZu: true})"); pg.wait_for_timeout(450); z8 = z(f)
        row("U6", not z6b["auf"] and not z6b["blatt"] and z7["auf"] and not z8["auf"], {"nach digiLeserOeffne inhalt (nichts)": [z6b["auf"], z6b["blatt"]], "Griff": z7["auf"], "nach digiLeserZu": z8["auf"]})
        ctx.close()
        ctx, pg, f = oeffnen(390, 844, msg={"digiKopfApp": True, "unten": False, "zurueck": "schreibtisch"})
        f.evaluate("() => document.querySelector('.l-inhalt-griff') && document.querySelector('.l-inhalt-griff').click()"); pg.wait_for_timeout(450)
        zs = f.evaluate("() => { const b = document.querySelector('.l-inhalt .l-zur-app'); if (!b) return null; const r = b.getBoundingClientRect(); return [b.innerText.trim(), r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.width > 0] }")
        if zs and zs[1]: f.click(".l-inhalt .l-zur-app"); pg.wait_for_timeout(400)
        mz = nachrichten(pg, "digiZurueck"); z9 = z(f)
        row("U7", bool(zs) and zs[0] == "Schreibtisch" and zs[1] and "schreibtisch" in mz and not z9["auf"], {"Knopf im Panel": zs, "an die App": mz[:2], "Panel danach offen": z9["auf"]})
        pg.evaluate("() => an({digiLeserOeffne: 'suche'})"); pg.wait_for_timeout(450)
        mk = f.evaluate("() => { const b = document.querySelector('.l-blatt'); if (!b) return null; const c = getComputedStyle(b); return [c.maskImage || c.webkitMaskImage, c.webkitMaskImage] }")
        row("U8", bool(mk) and all(x in (None, "none", "") for x in mk), {"mask-image des Blatts": mk})
        ctx.close()
        ctx, pg, f = oeffnen(1366, 768, handy=False)
        pc = f.evaluate("() => { const g = document.querySelector('.l-inhalt-griff'), n = document.querySelector('.l-inhalt'); const c = getComputedStyle(n);"
                        " return {griff: g ? getComputedStyle(g).display : 'fehlt', position: c.position, links: Math.round(n.getBoundingClientRect().left), sichtbar: c.visibility} }")
        ctx.close()
        row("U9", pc["griff"] in ("none", "fehlt") and pc["position"] == "sticky" and pc["links"] == 0 and pc["sichtbar"] == "visible", pc)
        b.close()
    row("U10", not fehler, fehler[:3])
    if fails: print("FAILURES: " + ", ".join(fails)); sys.exit(1)
    print("LESER R11 OK")
if __name__ == "__main__":
    main()
