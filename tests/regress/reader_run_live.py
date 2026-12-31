"""Running code in the reader (the ▶ button and live figures): the seven points of the PC check list, automatically.

    python3 tests/regress/reader_run_live.py --pyodide DIR [--dist dist] [--only R1,R7]
    python3 tests/regress/reader_run_live.py --stand-in      tests this script and the reader's side WITHOUT Pyodide
DIR (or DIGICHEM_PYODIDE_DIR) is a full Pyodide 0.27.7 folder: pyodide.js, pyodide.asm.*, python_stdlib.zip,
pyodide-lock.json and the wheels of numpy and matplotlib with everything they depend on. If a file is missing, all
points are NOT RUN (exit 1), with the names of the missing files.
  R1  template 1, coding task 1: sample solution, ▶ → „Richtig“, task solved, tick in the contents
  R2  wrong code → a red check line with a reason, no „Richtig“, nothing counted as solved
  R3  reload → the task stays solved, the own code is still there; with the computing task solved too, chapter 2 is open
  R4  sets 2, coding task 2 (counts): sample solution → solved
  R5  a package does not arrive → the sentence that Python could not be loaded, no hang, the button works again
  R6  guest (over the network, no account): ▶ runs, the result is gone after reload, a link to sign in, no request but GET
  R7  template 3: drag until Python computes live, choose the menu entry „Linie“ → a straight line („Kurve“ → a curve)
  R8  every figure Python can draw, all notebooks, German and English: the live picture at the start has exactly the texts
      of the built one; with each control at its first and last value no German text shares a word with the English one
  R9  every coding task of every notebook: starter code, function without return, SyntaxError, NameError, endless loop (one per
      notebook, three in the first) each get their own sentence, never "Python cannot load", and the button works again; the
      solution is right and its sentence does not start with a comma
--known start-here     its untranslated words are only reported (being rebuilt)
--stand-in replaces pyodide.js by a small script that hands the code to this machine's Python: it proves the reader's
logic, never that Pyodide itself works; it ends with STAND-IN OK, not with the green line.
exit 0 = READER RUN LIVE OK (real Pyodide) or READER RUN LIVE STAND-IN OK."""
import contextlib
import functools
import http.server
import io
import json
import os
import re
import socketserver
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]


def opt(key, default=None):
    return A[A.index(key) + 1] if key in A else default


DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
PYO = opt("--pyodide", os.environ.get("DIGICHEM_PYODIDE_DIR", ""))
STANDIN = "--stand-in" in A
TRACKED = "sets"      # R1-R3, R6 look at kept results: template and introduction keep none (n2, 27.12.2026)
ONLY = (opt("--only") or "R1,R2,R3,R4,R5,R6,R7,R8,R9").split(",")
CHROME = os.environ.get("DIGICHEM_CHROME") or None
VERSION = "0.27.7"
fails = []
sys.path.insert(0, HERE)
from _same_words import SAME  # noqa: E402


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", str(detail)[:260]), flush=True)
    if not ok:
        fails.append(name)


def missing(folder):
    """Names of the files a real run needs and the folder does not have."""
    core = ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]
    out = [f for f in core if not (folder and os.path.isfile(os.path.join(folder, f)))]
    if "pyodide-lock.json" in out:
        return out
    with open(os.path.join(folder, "pyodide-lock.json"), encoding="utf-8") as fh:
        lock = json.load(fh)
    if lock["info"].get("version") != VERSION:
        out.append("version %s instead of %s" % (lock["info"].get("version"), VERSION))
    todo, seen = ["numpy", "matplotlib"], set()
    while todo:
        name = todo.pop()
        if name in seen or name not in lock["packages"]:
            continue
        seen.add(name)
        todo += lock["packages"][name].get("depends", [])
        if not os.path.isfile(os.path.join(folder, lock["packages"][name]["file_name"])):
            out.append(lock["packages"][name]["file_name"])
    return out


STAND_IN_JS = r"""window.loadPyodide = async function (o) {
  const call = async b => { const r = await (await fetch('/stand-in', {method: 'POST', body: JSON.stringify(b)})).json(); if (r.error) throw new Error(r.error); return r; };
  let out = null;
  const need = async (p, cb) => { const r = await fetch(o.indexURL + 'numpy.whl'); if (!r.ok && cb && cb.errorCallback) cb.errorCallback('numpy did not load'); };
  return {loadPackage: need, loadPackagesFromImports: async () => {}, setStdout: x => { out = x.batched; }, setStderr: () => {},
    globals: {get: () => () => { const id = String(Math.random()), known = {};
      return {id, known, get: k => known[k]}; }},
    runPythonAsync: async (code, opt) => { const ns = opt.globals, r = await call({ns: ns.id, code, file: opt.filename || '<exec>'});
      if (r.out && out) out(r.out);
      for (const k in r.names) ns.known[k] = r.names[k] === 'function' ? {type: 'function'} : r.names[k];
      return r.value; }};
};"""
SPACES = {}
STATE = {"wheels": True, "other": 0}


def run_here(body):
    """One call of the stand-in: the reader's code in a namespace of this process (code of our own notebooks only)."""
    import ast
    ns = SPACES.setdefault(body["ns"], {"__name__": "x"})
    text = io.StringIO()
    try:
        tree = ast.parse(body["code"])
        last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        value = None
        with contextlib.redirect_stdout(text):
            exec(compile(tree, body.get("file") or "<exec>", "exec"), ns)
            if last is not None:
                value = eval(compile(ast.Expression(last.value), body.get("file") or "<exec>", "eval"), ns)
    except BaseException as exc:      # NbrwStop of the reader too
        return {"error": "Traceback\n%s: %s" % (type(exc).__name__, exc)}
    names = {}
    for k, v in ns.items():
        if callable(v):
            names[k] = "function"
        elif k == "_nbrw_r":
            names[k] = [bool(v[0]), str(v[1])]
    return {"out": text.getvalue().rstrip(), "names": names, "value": value if isinstance(value, (str, int, float)) else None}


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if STANDIN and self.path == "/stand-in":
            return self.reply(json.dumps(run_here(json.loads(body))).encode(), "application/json")
        STATE["other"] += 1
        self.send_error(405)

    def do_GET(self):
        path = self.path.split("?")[0]
        if re.fullmatch(r"/huelle/[^/]+/manifest\.json", path):      # as the own server does (E37)
            with open(os.path.join(DIST, path.lstrip("/")), encoding="utf-8") as fh:
                data = json.load(fh)
            data["pyodide"] = "/pyodide/%s/" % VERSION
            return self.reply(json.dumps(data).encode(), "application/json")
        m = re.match(r"^/pyodide/[^/]+/([\w.+-]+)$", path)
        if m:
            if m.group(1).endswith(".whl") and not STATE["wheels"]:
                return self.send_error(404)
            if STANDIN:
                return self.reply(STAND_IN_JS.encode() if m.group(1) == "pyodide.js" else b"x", "text/javascript")
        return super().do_GET()

    def translate_path(self, path):
        m = re.match(r"^/pyodide/[^/]+/([\w.+-]+)$", path.split("?")[0])
        return os.path.join(PYO, m.group(1)) if m else super().translate_path(path)

    def guess_type(self, path):
        return "application/wasm" if str(path).endswith(".wasm") else super().guess_type(path)


gone = [] if STANDIN else missing(PYO)
if gone:
    for r in ONLY:
        row(r, False, "NOT RUN: Pyodide folder %s: %d files missing (%s)" % (PYO or "not given", len(gone), ", ".join(gone[:6])))
    print("READER RUN LIVE NOT RUN")
    sys.exit(1)

from playwright.sync_api import sync_playwright  # noqa: E402

srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Handler, directory=DIST))
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
PORT = srv.server_address[1]
HULL = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
CARD = ".l-seite:not([hidden]) [data-kind=code][data-task=%s]"
STATUS = """(k) => { const t = document.querySelector('.l-seite:not([hidden]) [data-kind=code][data-task=' + k + ']'); return {
  st: t.getAttribute('data-st'), run: (t.querySelector('.l-runst') || {}).textContent, back: (t.querySelector('.l-rueck:not([hidden])') || {}).innerText || '',
  red: [...t.querySelectorAll('.l-tests li.l-no')].map(x => x.innerText), green: t.querySelectorAll('.l-tests li.l-ok').length, busy: t.querySelector('.nbrw-run').disabled,
  code: t.querySelector('textarea').value, copy: [...t.querySelectorAll('.l-aktionen button')].filter(b => !b.hidden).length}; }"""
SOLUTION = """(k) => { const c = (window.DIGICHEMJN.daten.code || []).find(x => x.task === k), l = c && c.loesung && c.loesung.code; return l ? (l.de || l.en || l) : null; }"""


def url(nb, host="127.0.0.1", lang="de"):
    with open(os.path.join(DIST, "inhalt", nb, "aktuell.json"), encoding="utf-8") as fh:
        v = json.load(fh)["v"]
    return "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (host, PORT, HULL, nb, v, lang)


def opened(ctx, nb, host="127.0.0.1", lang="de"):
    pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
    pg.goto(url(nb, host, lang))
    pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=40000)
    pg.wait_for_timeout(500)
    return pg


def run(pg, key, code, limit=120000):
    """Type the code, press ▶, wait for the end; the status of the task."""
    pg.fill(CARD % key + " textarea", code)
    pg.click(CARD % key + " .nbrw-run")
    pg.wait_for_function("(k) => !document.querySelector('.l-seite:not([hidden]) [data-kind=code][data-task=' + k + '] .nbrw-run').disabled",
                         arg=key, timeout=limit)
    pg.wait_for_timeout(300)
    return pg.evaluate(STATUS, key)


def straight(pg):
    """Is the drawn curve of the last figure a straight line? (largest path of the picture, distance from its chord)"""
    return pg.evaluate(r"""() => { const s = [...document.querySelectorAll('.l-seite:not([hidden]) .l-abb-bild svg')].pop();
      const P = [...s.querySelectorAll('path')].filter(p => !p.closest('defs')).map(p => (p.getAttribute('d').match(/-?[\d.]+ -?[\d.]+/g) || []).map(x => x.split(' ').map(Number))).filter(p => p.length >= 2);
      const st = [...s.querySelectorAll('path')].filter(p => !p.closest('defs') && /stroke-width: 2\.4/.test(p.getAttribute('style') || ''));
      const q = st.length ? (st[0].getAttribute('d').match(/-?[\d.]+ -?[\d.]+/g) || []).map(x => x.split(' ').map(Number)) : P.sort((a, b) => b.length - a.length)[0];
      const a = q[0], b = q[q.length - 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      return Math.max(...q.map(p => Math.abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L)); }""")


with sync_playwright() as p:
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": CHROME} if CHROME else {}))
    errs = []

    def context():
        c = b.new_context(viewport={"width": 1400, "height": 900})
        c.on("weberror", lambda e: errs.append(str(e.error)[:120]))
        return c

    ctx = context()
    if {"R1", "R2", "R3"} & set(ONLY):
        pg = opened(ctx, TRACKED)
        pg.evaluate("() => __nbReader.geh('k1', 'code')")
        pg.wait_for_timeout(300)
        sol = pg.evaluate(SOLUTION, "t1")
        name = re.search(r"def (\w+)\(([^)]*)\)", sol)
        bad = "def %s(%s):\n    return 0\n" % name.groups()
        s = run(pg, "t1", bad)
        row("R2", s["st"] != "solved" and s["red"] and "Richtig" not in s["back"], {k: s[k] for k in ("st", "red", "back")})
        s = run(pg, "t1", sol)
        done = pg.evaluate("() => __nbReader.tasks().filter(t => t.kind === 'code' && t.st === 'solved').length")
        # the reader takes "Richtig" off the tip (the heading says it): no comma or dash may be left in front
        loose = [x for x in s["back"].split("\n") if re.match(r"\s*[,;:–.]", x)]
        row("R1", s["st"] == "solved" and "Richtig" in s["back"] and not loose and not s["red"] and done == 1, {k: s[k] for k in ("st", "green", "back")})
        # chapter 2 waits for the computing task of chapter 1 too
        pg.evaluate("() => __nbReader.geh('k1', 'uebung')")
        pg.wait_for_timeout(300)
        for f in pg.evaluate("() => JSON.parse(atob(document.querySelector('.nbrw-task[data-task=t1]').getAttribute('data-a'))).f"):
            pg.fill('.nbrw-task[data-task=t1] .nbrw-input[data-f="%s"]' % f[0], str(f[1]).replace(".", ","))
        pg.click(".nbrw-task[data-task=t1] .nbrw-check")
        pg.wait_for_timeout(400)
        pg.reload()
        pg.wait_for_selector(".l-app[data-bereit]", state="attached")
        pg.wait_for_timeout(600)
        pg.evaluate("() => __nbReader.geh('k1', 'code')")
        pg.wait_for_timeout(300)
        s = pg.evaluate(STATUS, "t1")
        locked2 = not pg.evaluate("() => __nbReader.kapOffen(1)") or pg.evaluate("() => document.querySelector('[data-kind=code][data-task=t2]').getAttribute('data-st') === 'locked'")
        row("R3", s["st"] == "solved" and s["code"].strip() == sol.strip() and not locked2,
            "solved %s, own code kept %s, chapter 2 and its coding task open %s" % (s["st"], s["code"].strip() == sol.strip(), not locked2))
        pg.close()
    if "R4" in ONLY:
        c4 = context()
        pg = opened(c4, "sets")
        pg.evaluate("() => { const K = 'digichemjn.' + __nbReader.id + '.reader.'; localStorage.setItem(K + 'code.t1', 'skipped'); localStorage.setItem(K + 'task.t1', 'skipped'); }")
        pg.reload()
        pg.wait_for_selector(".l-app[data-bereit]", state="attached")
        pg.wait_for_timeout(500)
        pg.evaluate("() => __nbReader.geh('k2', 'code')")
        pg.wait_for_timeout(300)
        s = run(pg, "t2", pg.evaluate(SOLUTION, "t2"))
        row("R4", s["st"] == "solved" and "Richtig" in s["back"], {k: s[k] for k in ("st", "green", "back")})
        c4.close()
    if "R5" in ONLY:
        STATE["wheels"] = False
        c5 = context()
        pg = opened(c5, "vorlage")
        pg.evaluate("() => __nbReader.geh('k1', 'code')")
        pg.wait_for_timeout(300)
        s = run(pg, "t1", pg.evaluate(SOLUTION, "t1"))
        row("R5", s["st"] != "solved" and len(s["run"] or "") > 20 and not s["busy"], {k: s[k] for k in ("st", "run", "busy")})
        STATE["wheels"] = True
        c5.close()
    if "R6" in ONLY:
        c6 = context()
        pg = opened(c6, TRACKED, "leser.test")
        pg.evaluate("() => __nbReader.geh('k1', 'code')")
        pg.wait_for_timeout(300)
        other = STATE["other"]
        s = run(pg, "t1", pg.evaluate(SOLUTION, "t1"))
        link = pg.evaluate("() => [...document.querySelectorAll('.l-gast-hin a')].some(a => a.getAttribute('href') === '/anmelden')")
        pg.reload()
        pg.wait_for_selector(".l-app[data-bereit]", state="attached")
        pg.wait_for_timeout(500)
        pg.evaluate("() => __nbReader.geh('k1', 'code')")
        pg.wait_for_timeout(300)
        after = pg.evaluate(STATUS, "t1")["st"]
        row("R6", s["green"] >= 2 and not s["red"] and after != "solved" and link and STATE["other"] == other,
            "ran %d green, after reload %s, link %s, requests other than GET %d" % (s["green"], after, link, STATE["other"] - other))
        c6.close()
    if "R9" in ONLY:
        SAYS = {"de": ("Python kann hier nicht laden", "Noch nicht", "Richtig", "Fehlt ein return?", "länger als 10 Sekunden", "bricht mit einem Fehler ab"),
                "en": ("Python cannot load", "Not yet", "Correct", "Is a return missing?", "more than 10 seconds", "stops with an error")}
        ENDLESS = ["    while True:\n        pass\n", "    n = 1\n    while n > 0:\n        try:\n            n += 1\n        except:\n            pass\n",
                   "    import itertools\n    for i in itertools.count():\n        print(i)\n"]
        bad, count, slow, stops = [], 0, 0.0, 0
        names = [n for n in sorted(os.listdir(os.path.join(DIST, "inhalt"))) if opt("--nb") is None or n in opt("--nb").split(",")]
        # every notebook in German; one of them in English too, for the sentences
        for nr, (nb, lang) in enumerate([(n, "de") for n in names] + [(n, "en") for n in names if n == "sets"]):
            NOLOAD, NO, YES, NOTHING, LONG, BREAKS = SAYS[lang]
            c9 = context()
            pg = opened(c9, nb, "leser.test", lang)      # a guest: every chapter and task is open
            for pos, (key, kap) in enumerate(pg.evaluate("() => __nbReader.tasks().filter(t => t.kind === 'code').map(t => [t.key, t.kap])")):
                pg.evaluate("(k) => __nbReader.geh('k' + k, 'code')", kap)
                pg.wait_for_timeout(200)
                sol = pg.evaluate(SOLUTION, key)
                name = re.search(r"def (\w+)\(([^)]*)\)", sol or "")
                if not name or not pg.query_selector(CARD % key + " textarea"):
                    bad.append("%s %s: no function or no editor" % (nb, key))
                    continue
                count += 1
                head = "def %s(%s):\n" % name.groups()

                def said(what, code, *words, last=None):
                    """Run the code: it must not count as right, say every word, and never that Python cannot load."""
                    s = run(pg, key, code)
                    text = " ".join([s["back"], " ".join(s["red"]), pg.evaluate("(q) => (document.querySelector(q + ' .l-ausgabe') || {}).innerText || ''", CARD % key)])
                    lack = [w for w in words if w not in text] + [w for w in [last] if w and w not in s["back"]]      # the sentence below belongs to this run
                    if NOLOAD in (s["run"] or "") or not s["red"] or lack or s["busy"]:
                        bad.append("%s %s %s: %s" % (nb, key, what, (["lacks " + lack[0]] if lack else []) + [(s["run"] or text)[:110]]))
                said("starter code", pg.evaluate("(q) => document.querySelector(q).value", CARD % key + " textarea"))
                said("without return", head + "    pass\n", NO, last=NOTHING)
                said("typing error", head + "    return (1\n", BREAKS, last="SyntaxError")
                said("unknown name", head + "    return not_there\n", NO, last="NameError")
                if pos < (3 if nr == 0 else 1):
                    t0 = time.time()
                    said("endless loop", head + ENDLESS[(nr + pos) % 3], last=LONG)
                    stops += 1
                    if time.time() - t0 > 20:
                        bad.append("%s %s endless loop: stopped only after %.0f s" % (nb, key, time.time() - t0))
                t0 = time.time()
                s = run(pg, key, sol)
                slow = max(slow, time.time() - t0)
                loose = [x for x in s["back"].split("\n") if re.match(r"\s*[,;:–.]", x)]
                if s["red"] or YES not in s["back"] or loose:
                    bad.append("%s %s solution: %s" % (nb, key, (loose or s["red"] or [s["run"]])[0][:90]))
            c9.close()
        for x in bad[:40]:
            print("     · " + x)
        row("R9", not bad and count > 0, "%d coding tasks: starter code, no return, SyntaxError, NameError, solution (slowest %.1f s); %d endless loops stopped; findings %d"
            % (count, slow, stops, len(bad)))
    if "R7" in ONLY:
        c7 = context()
        pg = opened(c7, "vorlage")
        pg.evaluate("() => { const K = 'digichemjn.' + __nbReader.id + '.reader.'; for (const t of ['t1', 't2']) localStorage.setItem(K + 'task.' + t, 'skipped'); }")
        pg.reload()
        pg.wait_for_selector(".l-app[data-bereit]", state="attached")
        pg.wait_for_timeout(500)
        pg.evaluate("() => __nbReader.geh('k3', 'abbildung')")
        pg.wait_for_timeout(500)
        SL = ".l-seite:not([hidden]) .nbrw-slider"
        pg.evaluate("(s) => { const r = document.querySelector(s + ' input[type=range]'); r.dispatchEvent(new Event('pointerdown', {bubbles: true})); r.value = r.max; r.dispatchEvent(new Event('input', {bubbles: true})); }", SL)
        live = True
        try:
            pg.wait_for_function("(s) => document.querySelector(s).getAttribute('data-live') === 'live'", arg=SL, timeout=120000)
        except Exception:
            live = False
        got = {}
        for word in ("Kurve", "Linie") if live else ():
            pg.click("%s .l-segb >> text=%s" % (SL, word))
            before = pg.evaluate("(s) => document.querySelector(s).getAttribute('data-live-kw')", SL)
            try:
                pg.wait_for_function("([s, b]) => document.querySelector(s).getAttribute('data-live-kw') !== b", arg=[SL, before], timeout=60000)
            except Exception:
                pass
            pg.wait_for_timeout(300)
            got[word] = (round(straight(pg), 2), pg.evaluate("(s) => document.querySelector(s).getAttribute('data-live-kw')", SL))
        words = pg.evaluate("() => [...document.querySelectorAll('.l-seite:not([hidden]) .l-abb-bild svg text')].map(t => t.textContent).filter(t => /[a-zA-Z]{3}/.test(t))")
        print("     words in the live picture (German reader): %s" % words)
        got["words"] = words
        row("R7", live and got["Linie"][0] < 0.5 < got["Kurve"][0], "live %s, bend %s" % (live, got))
        c7.close()
    if "R8" in ONLY:
        TEXTS = "(b) => [...b.querySelectorAll('svg text')].filter(t => t.style.display !== 'none').map(t => t.textContent.trim()).filter(Boolean).sort()"
        VALUES = "(b) => [...b.querySelectorAll('.l-zahl')].map(x => x.innerText.trim())"
        bad, count, states, seen = [], {}, 0, {}
        nbs = [n for n in sorted(os.listdir(os.path.join(DIST, "inhalt"))) if opt("--nb") is None or n in opt("--nb").split(",")]
        for nb in nbs:
            for lang in ("de", "en"):
                c8 = context()
                pg = c8.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
                pg.goto(url(nb, "leser.test").replace("lang=de", "lang=" + lang))
                pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=40000)
                pages = pg.evaluate("() => [...document.querySelectorAll('.l-seite[data-seite^=k]')].map(s => s.getAttribute('data-seite'))")
                for page in pages:
                    pg.evaluate("(k) => __nbReader.geh(k)", page)
                    pg.wait_for_timeout(250)
                    boxes = pg.query_selector_all('.l-seite[data-seite="%s"] .l-regler-box:not([data-tafel])' % page)
                    for bi, box in enumerate(boxes):
                        nr = int(box.get_attribute("data-nr"))
                        if not pg.evaluate("(n) => { const r = (window.DIGICHEMJN.daten.regler || []).find(x => x.nr === n); return !!(r && r.live && r.live.code); }", nr):
                            continue
                        pic = box.evaluate_handle("(b) => { let x = b; while (x && !x.matches('.l-abb-bild')) x = x.previousElementSibling; return x; }")
                        built = pic.evaluate(TEXTS)
                        key = "%s %s.%d" % (nb, page, bi + 1)

                        def moved(js, arg=None, box=box):
                            """Do it and wait until Python has answered for the new values."""
                            old = box.get_attribute("data-live-kw")
                            box.evaluate(js, arg)
                            for _ in range(400):
                                if box.get_attribute("data-live-kw") != old:
                                    break
                                pg.wait_for_timeout(50)
                            pg.wait_for_timeout(60)
                        moved("(b) => { const r = b.querySelector('input[type=range]'); r.dispatchEvent(new Event('pointerdown', {bubbles: true})); }")
                        if box.get_attribute("data-live") != "live" or not box.get_attribute("data-live-kw"):
                            bad.append("%s %s: Python did not draw it" % (key, lang))
                            continue
                        count[(nb, lang)] = count.get((nb, lang), 0) + 1
                        now = pic.evaluate(TEXTS)
                        if now != built:
                            bad.append("%s %s start: %s" % (key, lang, sorted(set(now) ^ set(built))[:6]))
                        words = set(now)
                        for q in range(box.evaluate("(b) => b.querySelectorAll('.l-rz').length")):
                            n = box.evaluate("(b, q) => b.querySelectorAll('.l-rz')[q].querySelectorAll('.l-segb').length", q)
                            for i in range(n or 2):
                                moved("""(b, [q, i, n]) => { const z = b.querySelectorAll('.l-rz')[q], r = z.querySelector('input[type=range]');
                                  if (n) z.querySelectorAll('.l-segb')[i].click(); else { r.value = i ? r.max : r.min; r.dispatchEvent(new Event('input', {bubbles: true})); } }""", [q, i, n])
                                states += 1
                                words |= set(pic.evaluate(TEXTS))
                                if lang == "de":
                                    for t in pic.evaluate(TEXTS):
                                        if re.search(r"\d\.\d", t):
                                            bad.append("%s de: decimal point in %r" % (key, t[:40]))
                        seen[(key, lang)] = words
                c8.close()
                SPACES.clear()
        for (key, lang), words in seen.items():
            if lang == "de":
                en = {w.lower() for t in seen.get((key, "en"), ()) for w in re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", t)}
                for t in sorted(words):
                    same = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", t) if w.lower() in en and w.lower() not in SAME]
                    if same:
                        bad.append("%s: %r (%s)" % (key, t[:50], ", ".join(same)))
        known = [x for x in sorted(set(bad)) if x.split(" ")[0] in (opt("--known") or "").split(",") and re.search(r": '.*' \(", x)]
        for x in known:
            print("     (known) " + x)
        bad = [x for x in sorted(set(bad)) if x not in known]
        for x in bad[:25]:
            print("     · " + x)
        row("R8", not bad and sum(count.values()) > 0, "%d live figures German, %d English, %d states, findings %d (+%d known untranslated)"
            % (sum(v for k, v in count.items() if k[1] == "de"), sum(v for k, v in count.items() if k[1] == "en"), states, len(bad), len(known)))
    b.close()
srv.shutdown()
if errs:
    row("ERR", False, "%d page errors %s" % (len(errs), errs[:2]))
word = "READER RUN LIVE" + (" STAND-IN" if STANDIN else "")
print(word + " OK" + (" (reader logic only, Pyodide itself not checked)" if STANDIN else "") if not fails else word + " RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
