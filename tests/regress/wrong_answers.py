"""Expected wrong answers get a sentence of their own, right answers in any spelling are accepted (track T, 27.12.2026).

    python3 tests/regress/wrong_answers.py [--dist dist] [--nb <notebooks/ of a Lab build>] [--only sets] [--seeds 25] [--pyodide DIR] [--no-reader]
Notebook by notebook: every notebook that has a file tests/wrong_answers/<id>.py (coding exercises: wrong programs with a
piece of their sentence, other right ways). The computing exercises name their wrong answers themselves (wrong= in
numeric_answer / choice_answer).
In the notebook's own code, many draws of the personal numbers:
  W1  every computing exercise names at least two wrong answers in every draw, no two with the same value
  W2  each of them is refused and gets its sentence; the right answer gets none
  W3  no sentence gives the result away (a right number of the draw that the sentence does not have in other draws too)
  W4  the right answer is accepted as 7, 7.0, "7,00", with blanks (one choice: the right option)
  W5  every wrong program gets its sentence, every other right way is accepted
In the reader, German and English:
  W6  each wrong answer typed in shows exactly its sentence in the language of the page; the right one is accepted
  W7  each wrong program shows its sentence (real Pyodide; without --pyodide / DIGICHEM_PYODIDE_DIR: NOT RUN)
exit 0 = WRONG ANSWERS OK."""
import contextlib
import functools
import glob
import http.server
import importlib.util
import io
import json
import os
import random
import re
import socketserver
import sys
import threading
import warnings

import matplotlib

matplotlib.use("Agg")
import IPython.display as ipd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

warnings.simplefilter("ignore")
ipd.display = lambda *a, **k: None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import megasrc  # noqa: E402

A = sys.argv[1:]


def opt(key, default=None):
    return A[A.index(key) + 1] if key in A else default


DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
PYO = opt("--pyodide", os.environ.get("DIGICHEM_PYODIDE_DIR", ""))
LAB = os.path.abspath(opt("--nb", os.path.join(ROOT, "notebooks")))      # notebooks/ of a Lab build (its cell carries the whole code)
if LAB.endswith(".ipynb"):
    LAB = os.path.dirname(os.path.dirname(LAB))
N = int(opt("--seeds", "25"))
IDS = [os.path.basename(p)[:-3] for p in sorted(glob.glob(os.path.join(ROOT, "tests", "wrong_answers", "*.py"))) if not p.endswith("list_html.py")]
if opt("--only"):
    IDS = [i for i in IDS if i in opt("--only").split(",")]
fails = []


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", str(detail)[:300]), flush=True)
    if not ok:
        fails.append(name)


def cases(nid):
    spec = importlib.util.spec_from_file_location("cases_" + nid, os.path.join(ROOT, "tests", "wrong_answers", nid + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def plain(x):
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", str(x))).strip()


def number(v):
    return str(int(v)) if float(v) == int(v) else repr(round(float(v), 6))


def in_notebook(nid):
    path = sorted(glob.glob(os.path.join(LAB, nid, "*_v*.ipynb")))[-1]
    with open(path, encoding="utf-8") as fh:
        cell = "".join(max(json.load(fh)["cells"], key=lambda c: len("".join(c["source"])))["source"])
    code = compile("\n".join(x for x in megasrc.expand(cell).splitlines() if not x.strip().startswith("%pip")), "nb", "exec")
    case, bad = cases(nid), {k: [] for k in ("W1", "W2", "W3", "W4", "W5")}
    rows_seen, spell, progs, away, free = 0, 0, 0, {}, {}
    for k in range(N):
        random.seed(7000 + k)
        G = {"__name__": "__main__", "display": lambda *a, **k: None}
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            exec(code, G)
        for e in list(G["_NBRW"].values()):
            if e.get("kind") not in ("calc", "choice"):
                continue
            task, tag = e.get("task"), "%s seed %d %s" % (nid, k, e.get("task"))
            ans = e["answer"]() if callable(e["answer"]) else e["answer"]
            choice = e["kind"] == "choice"
            right = {"": float(ans)} if choice else {f: float(v[0] if isinstance(v, (tuple, list)) else v) for f, v in ans.items()}
            rows = G["_wrong_rows"](task)
            if len(rows) < 2:
                bad["W1"].append("%s: only %d wrong answers" % (tag, len(rows)))

            def judge(vals, raws=None):
                if choice:
                    ok, tip = e["check"](int(vals[""]), e["options"][int(vals[""])])
                else:
                    ok, tip = e["check"](dict(vals))
                return bool(ok), None if ok else G["_wrong_say"](task, vals, raws)
            if not judge(right)[0] or G["_wrong_say"](task, right):
                bad["W2"].append(tag + ": the right answer is refused or gets a sentence")
            for f, v, say in rows:
                rows_seen += 1
                ok, tip = judge(dict(right, **{f: v}))
                if ok or tip != say:
                    bad["W2"].append("%s %s = %s: %s" % (tag, f, number(v), "accepted" if ok else tip))
                nums = set(re.findall(r"\d+(?:[.,]\d+)?", plain(say)))
                hit = nums & {number(x) for x in right.values()} if not choice else set()
                (away if hit else free).setdefault((task, plain(say)), "%s: %s" % (tag, sorted(hit)))
            if not choice:
                for form in (lambda v: number(v), lambda v: "%.1f" % v if v == int(v) else number(v),
                             lambda v: number(v) + (",00" if v == int(v) else ""), lambda v: " " + number(v).replace(".", ",") + " "):
                    raws = {f: form(v) for f, v in right.items()}
                    vals = {f: G["_parse_num"](s) for f, s in raws.items()}
                    spell += 1
                    if None in vals.values() or not judge(vals)[0] or not all(G["_streng_ok"](ans[f], vals[f], raws[f]) for f in vals):
                        bad["W4"].append("%s: %r refused" % (tag, raws))
        if k < 3:      # the programs do not depend on the draw: three draws are enough
            for key, fn in G["_PRUEFE"].items():
                chk = fn if callable(fn) else (fn.get("check") if isinstance(fn, dict) else fn[0])
                if len(case.WRONG.get(key, [])) < 2 or not case.RIGHT.get(key):
                    bad["W5"].append("%s %s: fewer than two wrong programs or no other right way" % (nid, key))

                def tried(src, chk=chk):
                    ns = {"__name__": "x"}
                    with contextlib.redirect_stdout(io.StringIO()):
                        exec(src, ns)
                        try:
                            return chk(ns)
                        except Exception as ex:
                            return False, "check raised %r" % ex
                for src, piece in case.WRONG.get(key, []):
                    progs += 1
                    ok, tip = tried(src)
                    if ok or piece not in tip:
                        bad["W5"].append("%s %s: wanted “%s”, got %s" % (nid, key, piece, "accepted" if ok else tip))
                for src in case.RIGHT.get(key, []):
                    progs += 1
                    ok, tip = tried(src)
                    if not ok:
                        bad["W5"].append("%s %s: right way refused: %s (%s)" % (nid, key, tip, src.replace("\n", " ")[:80]))
        plt.close("all")
    bad["W3"] = ["%s %s" % (v, k[1][:80]) for k, v in away.items() if k not in free]
    for w in bad:
        for x in sorted(set(bad[w]))[:12]:
            print("     · " + x)
    row("W1", not bad["W1"], "%s: %d draws, exercises with fewer than two expected wrong answers: %d" % (nid, N, len(bad["W1"])))
    row("W2", not bad["W2"], "%d wrong answers, without their sentence: %d" % (rows_seen, len(bad["W2"])))
    row("W3", not bad["W3"], "sentences that give the result away: %d" % len(bad["W3"]))
    row("W4", not bad["W4"], "%d spellings of right answers, refused: %d" % (spell, len(bad["W4"])))
    row("W5", not bad["W5"], "%d programs, wrong sentence or right way refused: %d" % (progs, len(bad["W5"])))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm", ".js": "text/javascript"}

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if re.fullmatch(r"/huelle/[^/]+/manifest\.json", path):
            with open(os.path.join(DIST, path.lstrip("/")), encoding="utf-8") as fh:
                data = json.dumps(dict(json.load(fh), pyodide="/pyodide/0.27.7/")).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return None
        return super().do_GET()

    def translate_path(self, path):
        m = re.match(r"^/pyodide/[^/]+/([\w.+-]+)$", path.split("?")[0])
        return os.path.join(PYO, m.group(1)) if m and PYO else super().translate_path(path)


SAID = "(q) => { const r = document.querySelector(q + ' .l-rueck:not([hidden])'); return r ? r.innerText : ''; }"
CARD = ".l-seite:not([hidden]) "


def in_reader(nid, port, browser):
    with open(os.path.join(DIST, "inhalt", nid, "aktuell.json"), encoding="utf-8") as fh:
        ver = json.load(fh)["v"]
    with open(os.path.join(DIST, "inhalt", nid, ver, "daten.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    hull, case = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1], cases(nid)
    typed, ran, bad, codebad = 0, 0, [], []
    live = bool(PYO and glob.glob(os.path.join(PYO, "numpy*.whl")))
    for lang in ("de", "en"):
        c = browser.new_context(viewport={"width": 1400, "height": 900})
        pg = c.new_page()
        pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")      # the guided tour would cover the page
        pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (port, hull, nid, ver, lang))      # a guest: all open
        pg.wait_for_selector(".l-app[data-bereit]", state="attached")
        pg.wait_for_timeout(500)
        kaps = dict(pg.evaluate("() => __nbReader.tasks().filter(t => t.kind !== 'code').map(t => [t.key, t.kap])"))
        ckaps = dict(pg.evaluate("() => __nbReader.tasks().filter(t => t.kind === 'code').map(t => [t.key, t.kap])"))
        for t in data["aufgaben"]:
            key = t["task"]
            pg.evaluate("(k) => __nbReader.geh('k' + k, 'uebung')", kaps[key])
            pg.wait_for_timeout(200)
            q = CARD + ".l-aufg"
            for _ in range(4):      # open every hint first: after three wrong tries the reader asks for the next one
                b = pg.query_selector(q + " button:has-text('%s')" % ("Hinweis" if lang == "de" else "Hint"))
                if b and b.is_visible() and not re.search(r"ausblenden|hide", b.inner_text(), re.I):
                    b.click()
                    pg.wait_for_timeout(60)
            a, rows = t["antwort"], (t.get("falsch") or {}).get(lang) or []
            if len(rows) < 2:
                bad.append("%s %s %s: %d sentences in the package" % (nid, lang, key, len(rows)))

            def answer(values):
                if "c" in a:
                    pg.locator(q + " input[type=radio]").nth(int(values[""])).check(force=True)
                else:
                    for f, v in values.items():
                        pg.fill(q + ' .nbrw-input[data-f="%s"]' % f, number(v).replace(".", "," if lang == "de" else "."))
                pg.click(q + " .nbrw-check")
                pg.wait_for_timeout(60)
                return plain(pg.evaluate(SAID, q))
            right = {"": a["c"]} if "c" in a else {f[0]: f[1] for f in a["f"]}
            for f, v, say in rows:
                typed += 1
                got = answer(dict(right, **{f: v}))
                if plain(say) not in got:
                    bad.append("%s %s %s %s=%s: %s" % (nid, lang, key, f, number(v), got[:140]))
            got = answer(right)
            if ("Richtig" if lang == "de" else "Correct") not in got:
                bad.append("%s %s %s: right answer: %s" % (nid, lang, key, got[:140]))
        if live:
            for key, progs in case.WRONG.items():
                pg.evaluate("(k) => __nbReader.geh('k' + k, 'code')", ckaps[key])
                pg.wait_for_timeout(200)
                q = CARD + "[data-kind=code][data-task=%s]" % key
                for src, piece in progs + [(s, None) for s in case.RIGHT[key]]:
                    pg.fill(q + " textarea", src)
                    pg.click(q + " .nbrw-run")
                    pg.wait_for_function("(q) => !document.querySelector(q + ' .nbrw-run').disabled", arg=q, timeout=120000)
                    pg.wait_for_timeout(60)
                    ran += 1
                    got, yes = plain(pg.evaluate(SAID, q)), "Richtig" if lang == "de" else "Correct"
                    if piece is None:
                        ok = yes in got
                    elif lang == "en":
                        ok = piece in got
                    else:      # German: a real sentence, not the English one
                        ok = yes not in got and piece not in got and len(got) > 20 and not re.search(r"\b(the|your|you|is|not)\b", got)
                    if not ok:
                        codebad.append("%s %s %s (%s): %s" % (nid, lang, key, piece or "right way", got[:160]))
        c.close()
    for x in (bad + codebad)[:30]:
        print("     · " + x)
    row("W6", (typed > 0 or not data["aufgaben"]) and not bad, "%s: %d answers typed in the reader (de, en), without their sentence: %d" % (nid, typed, len(bad)))
    row("W7", live and not codebad, "NOT RUN: no Pyodide with packages (--pyodide DIR)" if not live
        else "%s: %d programs in the reader (de, en), not as expected: %d" % (nid, ran, len(codebad)))


for nid in IDS:
    in_notebook(nid)
if "--no-reader" not in A:
    from playwright.sync_api import sync_playwright
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Handler, directory=DIST))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        chrome = os.environ.get("DIGICHEM_CHROME")
        b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": chrome} if chrome else {}))
        for nid in IDS:
            in_reader(nid, srv.server_address[1], b)
        b.close()
print("WRONG ANSWERS OK" if not fails else "WRONG ANSWERS RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
