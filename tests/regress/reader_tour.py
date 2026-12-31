"""The guided tour of the introduction (start-here) in the reader (n2, Sase 27.12.2026).

    python3 tests/regress/reader_tour.py [--dist dist]
  R1  one source: toolkit/reader/js/reader/19-intro.js = digi-app/web/shared/intro.js (when digi-app lies beside digichemjn)
  R2  it starts by itself on the first opening, not on the second; the button under the contents starts it again
  R3  every step with real clicks: a part is lit, "to do" before, "Geschafft" after; the bubble covers neither the lit part nor the bar
      and stands inside the window; laptop, monitor, large monitor and phone, light and dark
  R4  no other notebook has a tour or the button
  R5  nothing is kept as progress; the switches of the last step go back
  R6  English: every text of the tour is translated
  R7  cell output (Jupyter: page around the output; VS Code: a frame as tall as its content): bubble, bar and light stand inside the reader's box
  R8  no page errors
exit 0 = READER TOUR OK."""
import contextlib
import glob
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from _reader_pages import NBS, address, context, launch, ready, serve  # noqa: E402

V = ".l-seite:not([hidden]) "
KEY = "digichemjn.start-here.reader.tour"
INFO = """()=>{const o=document.querySelector('.dei');if(!o||!o.querySelector('.dei-nr').textContent||o.querySelector('.dei-kasten').style.visibility==='hidden')return null;
 const k=o.querySelector('.dei-kasten'),g=o.querySelector('.dei-ring'),n=o.querySelector('.dei-nav'),R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)};
 const cut=(a,b)=>Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));const K=R(k),G=g.hidden?null:R(g),N=R(n);
 return {nr:o.querySelector('.dei-nr').textContent,t:k.querySelector('h3').textContent,p:k.querySelector('p').textContent,tu:k.querySelector('.dei-tu').textContent,done:o.classList.contains('dei-getan'),lit:G,box:K,bar:N,covers:(G?cut(K,G):0)+cut(K,N),
  inside:K[0]>=0&&K[1]>=0&&K[2]<=innerWidth&&K[3]<=innerHeight,wide:document.documentElement.scrollWidth<=innerWidth}}"""
fails = []


def row(name, ok, info=""):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", info), flush=True)
    if not ok:
        fails.append(name)


def state(pg, want=None, ms=9000):
    """The bubble once it stands (and shows step number `want`), or None."""
    for _ in range(ms // 150):
        s = pg.evaluate(INFO)
        if s and (want is None or s["nr"].startswith("%d " % want)):
            pg.wait_for_timeout(250)
            return pg.evaluate(INFO)
        pg.wait_for_timeout(150)
    return None


def act(pg, title):
    """Does what the step asks for, with real clicks through the light."""
    o = dict(timeout=4000)
    if title == "Inhalt":
        pg.locator(".l-toc .l-toc-a:visible").filter(has=pg.locator(".l-nr", has_text="2")).first.click(**o)
    elif title == "Weiterblättern":
        pg.locator(V + ".l-naechstes").click(**o)
    elif title == "Suchen":
        pg.keyboard.type("Küvette")
    elif title == "Formel und Begriff":
        pg.locator(V + ".l-glos").first.click(**o)
    elif title == "Abbildung":
        x = pg.locator(V + ".l-abb input[type=range]").first
        b = x.bounding_box()
        pg.mouse.click(b["x"] + b["width"] * .8, b["y"] + b["height"] / 2)
    elif title == "Antwort prüfen":
        pg.locator(V + "input.nbrw-input").first.fill("1")
        pg.locator(V + ".nbrw-check").first.click(**o)
    elif title == "Hinweis":
        for _ in range(2):
            pg.locator(V + ".nbrw-hintbtn").first.click(**o)
            pg.wait_for_timeout(250)
    elif title == "Lösung":
        pg.locator(V + ".nbrw-solbtn").first.click(**o)
    elif title == "Code ausführen":
        pg.locator(V + "textarea").fill("def absorbance(e, c, d):\n    return e * c * d\n")
        pg.locator(V + ".nbrw-run").click(**o)
    elif title == "Notiz":
        pg.locator(V + ".l-text > .l-lt").first.hover(**o)
        pg.locator(".l-notiz-knopf").click(**o)
    elif title == "Üben einstellen":
        pg.locator(".l-blatt-aa .l-schalter").nth(1).click(**o)


def walk(pg, name):
    bad, i = [], 1
    s = state(pg, 1)
    total = int(s["nr"].split()[-1]) if s else 0
    while s:
        if s["done"] or not s["lit"] or s["covers"] or not s["inside"] or not s["wide"]:
            bad.append("%s before %s" % (s["t"], s))
        try:
            act(pg, s["t"])
        except Exception as e:
            bad.append("%s: %s" % (s["t"], str(e)[:120]))
        for _ in range(60):
            z = pg.evaluate(INFO)
            if z and z["done"]:
                break
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(700)
        z = pg.evaluate(INFO)
        if not z or not z["done"] or z["covers"] or not z["inside"]:
            bad.append("%s after %s" % (s["t"], z))
        if os.environ.get("SHOTS"):
            pg.screenshot(path="%s/%s-%02d.png" % (os.environ["SHOTS"], name, i))
        pg.locator(".dei-wei").click()
        i += 1
        if i > total:
            break
        s = state(pg, i)
        if not s:
            bad.append("step %d does not come" % i)
    pg.wait_for_timeout(400)
    return i - 1, total, bad + (["the tour does not end"] if pg.evaluate("()=>!!document.querySelector('.dei')") else [])


def cell_output(b, errors):
    """The .ipynb's cell run like a notebook program does it: its HTML in a page (Jupyter) and in a tall frame (VS Code)."""
    files = sorted(glob.glob(os.path.join(ROOT, "notebooks", "start-here", "*.ipynb")))
    if not files:
        return False, "no .ipynb"
    from jupyter_client.manager import start_new_kernel
    with open(files[-1], encoding="utf-8") as fh:
        code = "".join(next(c for c in json.load(fh)["cells"] if c["cell_type"] == "code")["source"])
    out, res = [], {}
    with tempfile.TemporaryDirectory() as home, contextlib.redirect_stderr(io.StringIO()):
        km, kc = start_new_kernel(kernel_name="python3", cwd=home, env=dict(os.environ, HOME=home, DIGICHEM_LANG="de"))
        try:
            kc.execute_interactive(code, timeout=300, output_hook=lambda m: out.append(m["content"].get("data", {}).get("text/html", ""))
                                   if m["msg_type"] in ("display_data", "execute_result") else None)
        finally:
            kc.stop_channels()
            km.shutdown_kernel(now=True)
    html = "".join(out)
    head = "<!doctype html><meta charset=utf-8>"
    docs = {"/jupyter": head + "<body style='margin:0'><div style='height:100vh;overflow:auto'><div style='height:180px'>cell</div>%s<div style='height:400px'></div></div>" % html,
            "/web": head + "<body class='vscode-dark' style='margin:0;padding-top:180px'>%s" % html,
            "/vscode": head + "<body style='margin:0'><div style='height:100vh;overflow:auto'><iframe src='/web' style='display:block;width:100%;height:4000px;border:0'></iframe></div>"}
    for name in ("jupyter", "vscode"):
        cx = b.new_context(viewport={"width": 1366, "height": 900}, locale="de-DE")
        cx.route("http://nb.test/**", lambda r: r.fulfill(content_type="text/html", body=docs.get("/" + r.request.url.split("/", 3)[3], "")))
        pg = cx.new_page()
        pg.on("pageerror", lambda e: errors.append("%s: %s" % (name, str(e)[:150])))
        pg.goto("http://nb.test/" + name)
        f = None
        for _ in range(60):
            for x in pg.frames:
                with contextlib.suppress(Exception):
                    if x.evaluate("()=>!!window.__nbTour"):
                        f = x
            if f:
                break
            pg.wait_for_timeout(250)
        if not f:
            res[name] = "no reader"
            continue
        pg.wait_for_timeout(3500)
        by_itself = bool(f.evaluate(INFO))
        if not by_itself:
            f.evaluate("()=>__nbTour.start()")
        steps, bad = f.evaluate("()=>__nbTour.schritte().length"), []
        for i in range(1, steps + 1):
            s = state(f, i)
            r = f.evaluate("()=>{const r=__nbReader.wrap.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)}")
            if not s or not s["lit"] or s["covers"] or s["box"][1] < r[1] or s["bar"][3] > r[3] or s["lit"][1] < r[1] - 1 or s["lit"][3] > r[3] + 1:
                bad.append("%d %s in %s" % (i, s and [s["t"], s["lit"], s["box"], s["bar"], s["covers"]], r))
            if os.environ.get("SHOTS") and i in (1, 3, 6):
                pg.screenshot(path="%s/%s-%d.png" % (os.environ["SHOTS"], name, i))
            f.evaluate("()=>document.querySelector('.dei-wei').click()")
        res[name] = bad or "%d steps, by itself: %s, %s" % (steps, by_itself, f.evaluate("()=>__nbTour.schritte().join(' · ')"))
        cx.close()
    return all(isinstance(x, str) and "steps" in x for x in res.values()), res


def main():
    from playwright.sync_api import sync_playwright
    a, c = os.path.join(ROOT, "toolkit/reader/js/reader/19-intro.js"), os.path.join(os.path.dirname(ROOT), "digi-app/web/shared/intro.js")
    if os.path.isfile(c):
        same = os.path.isfile(a) and open(a, "rb").read() == open(c, "rb").read()
        row("R1", same, "one source" if same else "the two files differ")
    port, errors = serve(), []
    with sync_playwright() as p:
        b = launch(p)

        def fresh(cx, nb="start-here", lang="de", host="127.0.0.1"):
            pg = cx.new_page()
            pg.on("pageerror", lambda e: errors.append(nb + ": " + str(e)[:150]))
            pg.goto(address(port, nb, lang, host))
            ready(pg)
            return pg

        cx = context(b, "laptop")
        pg = fresh(cx)
        first = state(pg, 1)
        pg.close()
        pg = fresh(cx)
        pg.wait_for_timeout(3000)
        second = pg.evaluate(INFO)
        button = pg.locator(".l-tour-start")
        if button.count():
            button.click()
        row("R2", first and not second and state(pg, 1), "first %s · second opening %s · button %d" % (first and first["nr"], second and second["nr"], button.count()))
        cx.close()

        for size, theme in (("laptop", "dark"), ("laptop", "light"), ("monitor", "light"), ("gross", "dark"), ("handy", "light"), ("handy", "dark")):
            cx = context(b, size, theme)
            pg = fresh(cx)
            n, total, bad = walk(pg, size + "-" + theme)
            row("R3", total == (10 if size == "handy" else 11) and n == total and not bad, "%s %s: %d of %d steps %s" % (size, theme, n, total, bad[:2]))
            if size == "laptop" and theme == "dark":
                kept = pg.evaluate("()=>Object.keys(localStorage).filter(k=>/\\.reader\\.(task|code\\.|hint|gelesen|zahl|dset)/.test(k))")
                e = pg.evaluate("()=>__nbReader.einstellungen()")
                row("R5", not kept and e["rechnen"] and e["code"], "kept %s · switches %s/%s" % (kept, e["rechnen"], e["code"]))
            cx.close()

        others = {}
        cx = context(b, "laptop")
        for nb in NBS:
            if nb != "start-here":
                pg = fresh(cx, nb)
                pg.wait_for_timeout(2200)
                if pg.evaluate("()=>!!document.querySelector('.dei,.l-tour-start')||!!window.__nbTour"):
                    others[nb] = "tour"
                pg.close()
        row("R4", not others and bool(first), "%d other notebooks without a tour %s" % (len(NBS) - 1, others))
        cx.close()

        cx = context(b, "laptop")
        pg, s, left = fresh(cx, lang="en"), None, []
        s = state(pg, 1)
        total = int(s["nr"].split()[-1]) if s else 0
        with open(os.path.join(ROOT, "toolkit/reader/js/reader/20-tour.js"), encoding="utf-8") as fh:
            src = fh.read()
        for i in range(1, total + 1):
            s = state(pg, i)
            left += [x for x in (s["nr"].split()[1], s["t"], s["p"], s["tu"]) if "'%s': " % x in src] if s else ["step %d" % i]
            pg.locator(".dei-wei").click()
        row("R6", total and not left, "%d steps, German left: %s" % (total, left))
        cx.close()
        ok, info = cell_output(b, errors) if first else (False, "no tour")
        row("R7", ok, info)
        b.close()
    row("R8", not errors, errors[:3])
    print("READER TOUR OK" if not fails else "READER TOUR RED: " + ", ".join(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
