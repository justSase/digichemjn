"""Notebooks without tracked progress (Sase 27.12.2026: template and introduction).

    python3 tests/regress/untracked_progress.py [--root <digichemjn tree with dist/>]
  U1  the packages of start-here and vorlage say "fortschritt": false (meta.json, daten.json, both reading versions,
      metadata.digichemjn of the .ipynb); no other notebook says anything
  U2  in the website WITH an account: an exercise can be tried and checked („Richtig!“, „Lösung zeigen“), a hint opens, but no
      {digiFortschritt} and no place {digiOrt} go to the website; localStorage holds no result; after a reload all is open again;
      no locked chapter, no ring filled, no progress foot, no „Überspringen“
  U3  old progress (stored in the browser, sent by the account) is ignored, and it stays in the browser as it was
  U4  control: "sets" with the same steps still counts, stores and reports
  U5  alone over the network (guest): no line „Fortschritt und Kurse mit Konto“ either; settings show no progress code
  U6  kernel: pruefe() in a cell writes nothing into the browser; the kernel keeps no progress and no hints file
  U7  no page errors
exit 0 = UNTRACKED OK."""
import functools
import glob
import http.server
import json
import os
import socketserver
import sys
import threading

A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(A[A.index("--root") + 1]) if "--root" in A else os.path.dirname(os.path.dirname(HERE))
DIST = os.path.join(ROOT, "dist")
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
OFF = {"start-here", "vorlage"}
fails = []


def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det))
    sys.stdout.flush()
    if not ok:
        fails.append(n)


def load(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


def version(nb):
    return load(DIST, "inhalt", nb, "aktuell.json")["v"]


def u1():
    said = {}
    for nb in sorted(os.listdir(os.path.join(DIST, "inhalt"))):
        d = os.path.join(DIST, "inhalt", nb, version(nb))
        marks = [load(d, "meta.json").get("fortschritt"), load(d, "daten.json").get("fortschritt")]
        for lang in ("de", "en"):
            with open(os.path.join(d, "lesefassung.%s.html" % lang), encoding="utf-8") as f:
                marks.append(False if "data-nbrw-fortschritt='0'" in f.read(4000) else None)
        nbf = glob.glob(os.path.join(ROOT, "notebooks", nb, "*_v%s.ipynb" % version(nb)))
        marks.append(load(nbf[0])["metadata"]["digichemjn"].get("fortschritt") if nbf else "no .ipynb")
        said[nb] = marks
    row("U1", len(said) >= 6 and all(m == [False if nb in OFF else None] * 5 for nb, m in said.items()),
        " · ".join("%s %s" % (nb, "off" if m == [False] * 5 else "as before" if m == [None] * 5 else m) for nb, m in said.items()))


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=DIST))
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


APP = """<!doctype html><meta charset="utf-8"><title>App (Test)</title>
<style>html,body{margin:0;height:100%%;overflow:hidden}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0}</style>
<iframe src="%s"></iframe><script>window.__m=[];const L=%s,F=%s;
addEventListener('message',e=>{window.__m.push(e.data);if(e.data&&e.data.digiBereit){an({digiLernen:L});if(F)an({digiFortschrittSetzen:F})}});
function an(m){document.querySelector('iframe').contentWindow.postMessage(m,location.origin)}</script>"""
LEARN = {"rechnen": True, "code": True, "konto": True, "thema": "dark", "sprache": "de", "vorschlag": False}
STORED = """nb => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i);
  if (k.startsWith('digichemjn.' + nb + '.reader.') && /reader\\.(task|code|hint|dset|zahl|eingabe|gelesen|fortschritt)\\./.test(k)) o[k] = localStorage.getItem(k) } return o }"""
STATE = """() => { const seen = e => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden', n = s => [...document.querySelectorAll(s)].filter(seen).length;
  return { tasks: __nbReader.tasks().map(t => t.st), locks: document.querySelectorAll('.l-inhalt .l-gesperrt').length,
    rings: [...document.querySelectorAll('.l-inhalt .l-ring')].filter(r => r.dataset.anteil !== '0').length, foot: n('.l-inhalt .l-inhalt-fuss'),
    skip: n('.nbrw-skipbtn'), guestLine: document.querySelectorAll('.l-gast-hin').length } }"""


class Site:
    def __init__(self, browser, port, errors):
        self.b, self.port, self.errors = browser, port, errors
        self.tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))

    def url(self, host, nb):
        return "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (host, self.port, self.tv, nb, version(nb))

    def context(self, init=""):
        ctx = self.b.new_context(viewport={"width": 1366, "height": 768}, locale="de-DE", color_scheme="dark")
        if init:
            ctx.add_init_script(init)
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://leser.test", "http://127.0.0.1", "data:", "blob:")) else r.abort())
        return ctx

    def app(self, ctx, nb, stand=None):
        base = "http://127.0.0.1:%d" % self.port
        ctx.route(base + "/_app.html", lambda r: r.fulfill(status=200, content_type="text/html", body=APP % (self.url("127.0.0.1", nb), json.dumps(LEARN), json.dumps(stand))))
        pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
        pg.on("pageerror", lambda e: self.errors.append(nb + ": " + str(e)[:160]))
        pg.goto(base + "/_app.html", wait_until="load")
        pg.wait_for_timeout(2600)
        return pg, pg.frames[1]


def messages(pg, name):
    return pg.evaluate("n => window.__m.filter(x => x && typeof x === 'object' && n in x).length", name)


def work(pg, fr, nb):
    """Solve the first calculating exercise with the values of the package, open a hint of the next one, walk to the last chapter."""
    d = load(DIST, "inhalt", nb, version(nb), "daten.json")
    solved = False
    for t in d["aufgaben"]:
        a = t["antwort"] or {}
        chap = next((c["n"] for c in d["kapitel"] if c.get("task") == t["task"]), None)
        if not chap or (a.get("c") is None and not a.get("f")):
            continue
        fr.evaluate("k => __nbReader.geh('k' + k, 'uebung')", chap)
        pg.wait_for_timeout(400)
        box = fr.locator(".nbrw-task[data-task='%s']" % t["task"])
        if a.get("c") is not None:
            box.locator("input[type=radio][value='%s']" % a["c"]).check(force=True)
        else:
            for inp, f in zip(box.locator("input.nbrw-input").all(), a["f"]):
                inp.fill(repr(f[1]))
        hint = box.locator(".nbrw-hintbtn")
        if hint.is_visible():
            hint.click()
        box.locator(".nbrw-check").click()
        pg.wait_for_timeout(500)
        said = box.locator(".l-rueck").inner_text() or ""
        solved = "Richtig" in said and (nb not in OFF or "jetzt offen" not in said)
        break
    for k in range(1, len(d["kapitel"]) + 1):
        fr.evaluate("k => { __nbReader.geh('k' + k, 'ende') }", k)
        pg.wait_for_timeout(250)
    pg.wait_for_timeout(1300)
    return solved


def browser_rows():
    from playwright.sync_api import sync_playwright
    errors = []
    srv = serve()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
        site = Site(b, srv.server_address[1], errors)
        good, det = True, []
        for nb in sorted(OFF):
            ctx = site.context()
            pg, fr = site.app(ctx, nb)
            solved = work(pg, fr, nb)
            z, kept = fr.evaluate(STATE), fr.evaluate(STORED, nb)
            sent, place = messages(pg, "digiFortschritt"), messages(pg, "digiOrt")
            pg.reload(wait_until="load")
            pg.wait_for_timeout(2600)
            after = pg.frames[1].evaluate(STATE)
            ok = (solved and "solved" in z["tasks"] and not kept and sent == 0 and place == 0 and z["locks"] == z["rings"] == z["foot"] == z["skip"] == 0
                  and set(after["tasks"]) == {"open"})
            good = good and ok
            det.append("%s: checked %s, stored %d, sent %d + place %d, locks %d, rings %d, foot %d, after reload %s"
                       % (nb, solved, len(kept), sent, place, z["locks"], z["rings"], z["foot"], sorted(set(after["tasks"]))))
            ctx.close()
        row("U2", good, " · ".join(det))

        good, det = True, []
        for nb in sorted(OFF):
            old = {"digichemjn.%s.reader.task.t1" % nb: "solved", "digichemjn.%s.reader.gelesen.k1" % nb: "1"}
            init = "if (!sessionStorage.x) { sessionStorage.x = 1; const o = %s; for (const k in o) localStorage.setItem(k, o[k]) }" % json.dumps(old)
            ctx = site.context(init)
            pg, fr = site.app(ctx, nb, {"nb": nb, "stand": {"task.t2": {"stand": {"status": "solved"}, "geaendert": 1900000000000}, "lesen.k2": {"stand": {"status": "gelesen"}, "geaendert": 1900000000000}}})
            z, kept, sent = fr.evaluate(STATE), fr.evaluate(STORED, nb), messages(pg, "digiFortschritt")
            ok = set(z["tasks"]) == {"open"} and z["rings"] == 0 and kept == old and sent == 0
            good = good and ok
            det.append("%s: tasks %s, rings %d, stored %s, sent %d" % (nb, sorted(set(z["tasks"])), z["rings"], "as before" if kept == old else kept, sent))
            ctx.close()
        row("U3", good, " · ".join(det))

        ctx = site.context()
        pg, fr = site.app(ctx, "sets")
        solved = work(pg, fr, "sets")
        z, kept = fr.evaluate(STATE), fr.evaluate(STORED, "sets")
        sent, place = messages(pg, "digiFortschritt"), messages(pg, "digiOrt")
        row("U4", solved and bool(kept) and sent > 0 and place > 0 and z["locks"] > 0 and z["rings"] > 0 and z["foot"] == 1,
            "sets: stored %d, sent %d + place %d, locks %d, rings %d, foot %d" % (len(kept), sent, place, z["locks"], z["rings"], z["foot"]))
        ctx.close()

        good, det = True, []
        for nb in sorted(OFF):
            ctx = site.context()
            pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
            pg.on("pageerror", lambda e: errors.append("U5: " + str(e)[:160]))
            pg.goto(site.url("leser.test", nb), wait_until="load")
            pg.wait_for_timeout(2400)
            z = pg.evaluate(STATE)
            pg.evaluate("() => __nbReader.oeffne('aa')")
            pg.wait_for_timeout(300)
            text = pg.evaluate("() => { const d = document.querySelector('.l-blatt-aa'); return d ? d.innerText : 'no settings' }")
            ok = z["guestLine"] == 0 and z["foot"] == 0 and "Üben" in text and "ortschritt" not in text.replace("Setzt", "")
            good = good and ok
            det.append("%s: line %d, foot %d, settings mention progress %s" % (nb, z["guestLine"], z["foot"], "ortschritt" in text))
            ctx.close()
        row("U5", good, " · ".join(det))
        b.close()
    row("U7", not errors, "%d page errors %s" % (len(errors), errors[:3]))


def cell_script(nb):
    """What pruefe() in the shipped cell writes into its output for a solved exercise (toolkit/paketzelle_lauf.py)."""
    import IPython.display as ipd
    with open(os.path.join(ROOT, "toolkit", "paketzelle_lauf.py"), encoding="utf-8") as f:
        src = f.read()
    shown = []
    keep, ipd.display = ipd.display, lambda x, raw=False: shown.append(x)
    try:
        ns = {"_NBP_DATA": {"id": nb, "daten": load(DIST, "inhalt", nb, version(nb), "daten.json")}}
        exec(compile(src[src.index("_NBP_STATE = "):src.index("def _nbp_t(")], "paketzelle_lauf", "exec"), ns)
        ns["_nbp_say"](True, "richtig", "t1")
    finally:
        ipd.display = keep
    return "localStorage" in shown[0]["text/html"]


def kernel_writes(tracked):
    """The kernel's own stores (toolkit/chapter_template.py), run alone with a recorder in place of the files."""
    import ast
    with open(os.path.join(ROOT, "toolkit", "chapter_template.py"), encoding="utf-8") as f:
        src = f.read()
    names = {"_tracked", "progress_store", "progress_stored", "_hints_keep"}
    parts = [ast.get_source_segment(src, n) for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name in names]
    writes = []
    ns = {"META": {"fortschritt": tracked}, "_persist_ok": lambda: True, "_ls": lambda: None, "progress_code": lambda: "code",
          "_code_path": lambda nb_id=None: "x.progress", "_hints_path": lambda: "x.hints", "_HINTS_KEPT": {}, "_HINTS": {"t1": 1},
          "_fput": lambda path, text: writes.append(path)}
    exec("\n\n".join(parts), ns)
    ns["progress_store"]()
    ns["_hints_keep"]()
    return writes


def u6():
    v, s = (cell_script("vorlage"), kernel_writes(False)), (cell_script("sets"), kernel_writes(True))
    row("U6", v == (False, []) and s == (True, ["x.progress", "x.hints"]),
        "vorlage: browser %s, files %s · sets (control): browser %s, files %s" % (v + s))


if __name__ == "__main__":
    u1()
    browser_rows()
    u6()
    print("UNTRACKED OK" if not fails else "UNTRACKED RED: " + ", ".join(fails))
    sys.exit(1 if fails else 0)
