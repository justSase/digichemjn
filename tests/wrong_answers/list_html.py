"""The sentences for expected wrong answers as a table to read (German), taken from the finished build, never typed by hand.

    python3 tests/wrong_answers/list_html.py OUT_DIR [--dist dist] [--only sets,…]
Question and typed answers: the reader's own page and daten.json ("falsch"). Coding: every program of
tests/wrong_answers/<id>.py is run through the German check the reader carries. Writes OUT_DIR/<id>.html and index.html."""
import contextlib
import html
import importlib.util
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
DIST = os.path.abspath(A[A.index("--dist") + 1]) if "--dist" in A else os.path.join(ROOT, "dist")
OUT = os.path.abspath(A[0])
CSS = """:root{color-scheme:light dark;--bg:#fff;--fg:#1d2126;--mut:#5c6670;--ln:#dfe3e8;--hd:#f4f5f7}
@media(prefers-color-scheme:dark){:root{--bg:#15181c;--fg:#e6e9ed;--mut:#9aa4ae;--ln:#2c323a;--hd:#1d2228}}
body{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif;margin:0 auto;max-width:1100px;padding:24px 16px 60px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:34px 0 4px}p{margin:4px 0 10px}.m{color:var(--mut)}
table{border-collapse:collapse;width:100%;table-layout:fixed}th,td{border-top:1px solid var(--ln);padding:8px 10px;text-align:left;vertical-align:top;overflow-wrap:break-word}
th{background:var(--hd);font-weight:600}td:first-child,th:first-child{width:36%}pre{margin:0;white-space:pre-wrap;font:14px/1.45 ui-monospace,Consolas,monospace}
a{color:inherit}@media(max-width:640px){td:first-child,th:first-child{width:44%}td,th{padding:7px 6px;font-size:15px}pre{font-size:12px}}"""


def esc(x):
    return html.escape(str(x))


def page(title, body):
    return ("<!doctype html><html lang=de><meta charset=utf-8><meta name=viewport content='width=device-width'><title>%s</title><style>%s</style>"
            "<h1>%s</h1>%s</html>" % (esc(title), CSS, esc(title), body))


def number(v):
    return (str(int(v)) if float(v) == int(v) else ("%.4g" % v if abs(v) < 1e4 else "%.0f" % v)).replace(".", ",").replace("-", "−")


def program(src, name):
    """The lines that say something: from the def on, without the imports."""
    lines = [x for x in src.strip().split("\n") if not re.match(r"(from|import) ", x)]
    return "\n".join(lines)


def questions(nid, port, browser):
    """{task: question text}, {field: label} as the reader shows them."""
    hull = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
    with open(os.path.join(DIST, "inhalt", nid, "aktuell.json"), encoding="utf-8") as fh:
        ver = json.load(fh)["v"]
    pg = browser.new_context(viewport={"width": 1366, "height": 900}).new_page()
    pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
    pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=de" % (port, hull, nid, ver))
    pg.wait_for_selector(".l-app[data-bereit]", state="attached")
    pg.wait_for_timeout(500)
    out = {}
    for kind, key, kap in pg.evaluate("() => __nbReader.tasks().map(t => [t.kind, t.key, t.kap])"):
        pg.evaluate("([k, s]) => __nbReader.geh('k' + k, s)", [kap, "code" if kind == "code" else "uebung"])
        pg.wait_for_timeout(120)
        out[(kind == "code", key)] = pg.evaluate("""(code) => { const c = document.querySelector('.l-seite:not([hidden]) ' + (code ? '.l-code' : '.l-aufg:not(.l-code)'));
          if (!c) return ['', {}, []]; const b = c.querySelector(code ? '.l-frage' : '.l-aufg-body'), L = {};
          const k = b ? b.cloneNode(true) : null; if (k) k.querySelectorAll('.katex-mathml, annotation, [hidden]').forEach(e => e.remove());
          c.querySelectorAll('.nbrw-input').forEach(i => { L[i.getAttribute('data-f')] = (i.getAttribute('aria-label') || '').replace(/[=\\s]+$/, ''); });
          const O = [...c.querySelectorAll('.l-opt, .nbrw-opt')].map(o => o.innerText.trim());
          let q = ''; if (b) { const M = [...b.querySelectorAll('img, svg')].map(m => { const t = document.createElement('span'); t.textContent = ' [Formel] '; m.after(t); return t; }); q = b.innerText; M.forEach(t => t.remove()); } return [q, L, O]; }""", kind == "code")
    return out, ver


def main():
    sys.argv = ["x", "--dist", DIST, "--only", "-"]
    spec = importlib.util.spec_from_file_location("wa", os.path.join(ROOT, "tests", "regress", "wrong_answers.py"))
    src = open(spec.origin, encoding="utf-8").read().split("\nfor nid in IDS:\n")[0]
    wa = {"__name__": "wa", "__file__": spec.origin}
    exec(compile(src, spec.origin, "exec"), wa)
    from playwright.sync_api import sync_playwright
    ids = [f[:-3] for f in sorted(os.listdir(HERE)) if f.endswith(".py") and f != "list_html.py"]
    if "--only" in A:
        ids = [i for i in ids if i in A[A.index("--only") + 1].split(",")]
    srv = wa["socketserver"].ThreadingTCPServer(("127.0.0.1", 0), wa["functools"].partial(wa["Handler"], directory=DIST))
    srv.daemon_threads = True
    wa["threading"].Thread(target=srv.serve_forever, daemon=True).start()
    os.makedirs(OUT, exist_ok=True)
    index = []
    with sync_playwright() as p:
        chrome = os.environ.get("DIGICHEM_CHROME")
        b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": chrome} if chrome else {}))
        for nid in ids:
            asked, ver = questions(nid, srv.server_address[1], b)
            with open(os.path.join(DIST, "inhalt", nid, ver, "daten.json"), encoding="utf-8") as fh:
                data = json.load(fh)
            with open(os.path.join(DIST, "inhalt", nid, ver, "meta.json"), encoding="utf-8") as fh:
                meta = json.load(fh)
            t = meta.get("titel") or meta.get("title") or nid
            title = t.get("de") or t.get("en") if isinstance(t, dict) else str(t)
            body, n = [], 0
            for a in data["aufgaben"]:
                q, labels, opts = asked.get((False, a["task"]), ["", {}, []])
                rows = []
                for f, v, say in (a.get("falsch") or {}).get("de") or []:
                    rows.append("<tr><td>%s</td><td>%s</td></tr>" % (esc(opts[int(v)] if f == "" else "%s = %s" % (labels.get(f, f), number(v))), say))
                n += len(rows)
                body.append("<h2>Aufgabe %s · Rechnen</h2><p>%s</p><table><tr><th>Falsche Antwort<th>Satz im Leser</tr>%s</table>"
                            % (esc(a["task"][1:]), esc(re.sub(r"\n{2,}", "\n", q)).replace("\n", "<br>"), "".join(rows)))
            case = wa["cases"](nid)
            for c in data["code"]:
                q = asked.get((True, c["task"]), [""])[0]
                rows = []
                for src, _ in case.WRONG.get(c["task"], []):
                    ns, chk = {"__name__": "x"}, {"__name__": "x"}
                    with contextlib.redirect_stdout(io.StringIO()):
                        exec(src, ns)
                        exec(c["pruef"]["de"], chk)
                        ok, say = chk["_nbrw_check"](ns)
                    assert not ok, (nid, c["task"], src)
                    rows.append("<tr><td><pre>%s</pre></td><td>%s</td></tr>" % (esc(program(src, c["cname"])), say))
                n += len(rows)
                body.append("<h2>Aufgabe %s · Programmieren</h2><p>%s</p><table><tr><th>Falsches Programm<th>Satz im Leser</tr>%s</table>"
                            % (esc(c["task"][1:]), esc(q), "".join(rows)))
            head = "<p class=m>%d Sätze, Notebooks %s. Die Zahlen sind die eines Beispiels, jede Person bekommt eigene.</p>" % (n, ver)
            with open(os.path.join(OUT, nid + ".html"), "w", encoding="utf-8") as fh:
                fh.write(page("Rückmeldungen: " + title, head + "".join(body)))
            index.append("<li><a href='%s.html'>%s</a> <span class=m>%d Sätze</span>" % (nid, esc(title), n))
            print(nid, n, "sentences")
        b.close()
    if "--only" not in A:
        with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(page("Rückmeldungen auf falsche Antworten", "<ul>%s</ul>" % "".join(index)))


main()
