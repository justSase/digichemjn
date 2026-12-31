"""Reader snapshot (U0-L): every notebook in the reader, recorded once, compared after every change.

Purpose: safety net for the reader refactor (track T, step T7). The reader from
dist/ (huelle/<toolkit>/lesen.html) is opened as a guest (host name leser.test,
so no chapter lock) for every notebook in dist/inhalt/ and every page:

  pages   k1 … kN, fazit, quellen (by address), einf (by the contents list, PC only)
          x widths 1366x768, 1920x1080, 2560x1440, 390x844 (phone) x dark/light, German;
          plus English at 1366 dark
          -> visible text of the whole page (md5 + text), a picture of the window, page errors
  tasks   every exercise (.nbrw-task) at 1366 dark and on the phone, German: as opened,
          after a wrong answer (numeric fields), after every hint, after "show solution"
          -> text of the task after each step and a picture of the task at the end

Not covered: running Python in the reader (coding tasks need Pyodide; the container
proxy blocks cdn.jsdelivr.net and no local copy exists). Buttons that run code are
never clicked; every other request leaving the test server is blocked.

    python3 tests/reader/reader_snapshot.py record  --dir OUT [--dist dist] [--nb a,b] [--quick]
    python3 tests/reader/reader_snapshot.py compare --dir NEW --base OLD [--dist dist] [--nb a,b] [--quick]
    ... [--coverage]   also writes NEW/coverage.json: which characters of each reader piece ran (V8 block coverage)

compare records into NEW and compares with OLD: text must be equal, a picture may
differ in at most 0.2 % of its pixels (anti-aliasing noise; the digi-app page
snapshot uses the same bound), page errors must be equal. Exit 1 on any difference.
--quick: 1366 dark and phone dark only (for development, not as the gate).
--coverage: V8 precise block coverage of the reader script in every page and task run, mapped back to the
pieces in toolkit/reader/js (assemble.reader_js_files); never ran = candidate for dead code, not proof
(Python in the reader, the app's messages and rare states are not driven here). Not for the gate run.
Needs Playwright with Chromium (DIGICHEM_CHROME = path of the browser binary).
"""
from __future__ import annotations

import functools
import glob
import hashlib
import http.server
import json
import os
import re
import socketserver
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHROME = os.environ.get("DIGICHEM_CHROME") or ""
WIDTHS = {"1366": (1366, 768), "1920": (1920, 1080), "2560": (2560, 1440), "phone": (390, 844)}
PIXEL_LIMIT = 0.002
STILL = ("*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;"
         "transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}")
TEXT_JS = "() => (document.body.innerText || '').replace(/[ \\t\\u00a0]+/g, ' ').replace(/\\n\\s*\\n+/g, '\\n').trim()"
TASKS_JS = ("() => [...document.querySelectorAll('.nbrw-task[data-task]')]"
            ".filter(t => t.offsetParent).map(t => t.dataset.task)")
TASK_TEXT_JS = """k => { const t = document.querySelector('.nbrw-task[data-task="' + k + '"]'); return t ?
  (t.innerText || '').replace(/[ \\t\\u00a0]+/g, ' ').replace(/\\n\\s*\\n+/g, '\\n').trim() : null }"""
ANSWERS_JS = """k => { const t = document.querySelector('.nbrw-task[data-task="' + k + '"]');
  try { return JSON.parse(atob(t.getAttribute('data-a'))).f.map(x => x[1]) } catch (e) { return null } }"""
READY_JS = "() => document.fonts.ready.then(() => !!document.querySelector('.l-seite'))"
# layout state that the reader settles after fonts and resizes (short pages move together: data-l-dicht)
LAYOUT_JS = """() => { const w = document.querySelector('[data-l-dicht]'), d = document.documentElement;
  return [d.scrollHeight, d.scrollWidth, w ? w.getAttribute('data-l-dicht') : '', scrollY,
          [...document.querySelectorAll('.l-seite')].filter(e => e.offsetParent).map(e => e.offsetHeight).join()]
    .join('|') }"""


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def serve(dist: str) -> socketserver.ThreadingTCPServer:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a: object) -> None:
            pass
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=dist))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def settle(pg, rounds: int = 3, step: int = 250, limit: int = 40) -> None:
    """Wait until the layout state is the same in `rounds` samples in a row (at most limit samples)."""
    last, same = None, 0
    for _ in range(limit):
        now = pg.evaluate(LAYOUT_JS)
        same = same + 1 if now == last else 0
        if same >= rounds - 1:
            return
        last = now
        pg.wait_for_timeout(step)


def relayout(pg) -> None:
    """One width change and back, then settle. The reader decides whether a short page moves together
    (data-l-dicht) on page change, after the fonts and on a width change only; content that arrives later
    does not trigger it, so without this the picture depends on timing (measured: 3 of 640 pages)."""
    size = pg.viewport_size
    pg.set_viewport_size({"width": size["width"] + 1, "height": size["height"]})
    pg.wait_for_timeout(100)
    pg.set_viewport_size(size)
    settle(pg)


def md5(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


class Coverage:
    """Which characters of the reader script ran, over all pages (V8 precise block coverage, CDP Profiler)."""

    def __init__(self) -> None:
        sys.path.insert(0, os.path.join(ROOT, "toolkit"))
        import assemble
        self.files = assemble.reader_js_files()
        self.text = {f: assemble._read(f) for f in self.files}
        self.ran = {f: bytearray(len(self.text[f])) for f in self.files}
        self.pages = 0

    def start(self, ctx, pg):
        cdp = ctx.new_cdp_session(pg)
        cdp.send("Profiler.enable")
        cdp.send("Debugger.enable")
        cdp.send("Profiler.startPreciseCoverage", {"callCount": False, "detailed": True})
        return cdp

    @staticmethod
    def utf16_to_index(src: str) -> list[int]:
        out = []
        for i, ch in enumerate(src):
            out.append(i)
            if ord(ch) > 0xFFFF:
                out.append(i)
        out.append(len(src))
        return out

    def take(self, cdp, nb_id: str, toolkit: str) -> None:
        res = cdp.send("Profiler.takePreciseCoverage")["result"]
        for script in res:
            if not script["functions"]:
                continue
            src = cdp.send("Debugger.getScriptSource", {"scriptId": script["scriptId"]})["scriptSource"]
            if "__nbReaders" not in src:
                continue
            idx = self.utf16_to_index(src)
            ran = bytearray(len(src))
            ranges = sorted((r for fn in script["functions"] for r in fn["ranges"]),
                            key=lambda r: (r["startOffset"], -r["endOffset"]))
            for r in ranges:
                a, b = idx[min(r["startOffset"], len(idx) - 1)], idx[min(r["endOffset"], len(idx) - 1)]
                ran[a:b] = (b"\x01" if r["count"] else b"\x00") * (b - a)
            at = 0
            for f in self.files:
                piece, back = self.as_shipped(self.text[f], {"__NBREADV__": toolkit, "__NBREADID__": nb_id, "</": "<\\/"})
                pos = src.find(piece, at)
                if pos < 0:
                    raise SystemExit(f"coverage: piece {f} not found in the reader script")
                for i, v in enumerate(ran[pos:pos + len(piece)]):
                    if v:
                        self.ran[f][back[i]] = 1
                at = pos + len(piece)
            self.pages += 1
        cdp.send("Profiler.stopPreciseCoverage")

    @staticmethod
    def as_shipped(text: str, repl: dict) -> tuple[str, list[int]]:
        """The piece as the page runs it (placeholders filled, </ escaped: _nbread_js, lader.js) and, for each of its
        characters, the index of the source character it came from."""
        import re as _re
        out, back, last = [], [], 0
        for m in _re.finditer("|".join(_re.escape(k) for k in repl), text):
            out.append(text[last:m.start()]); back.extend(range(last, m.start()))
            v = repl[m.group(0)]
            out.append(v); back.extend([m.start()] * len(v))
            last = m.end()
        out.append(text[last:]); back.extend(range(last, len(text)))
        return "".join(out), back

    def save(self, path: str) -> None:
        import rjsmin
        out = {"pages": self.pages, "files": {}}
        for f in self.files:
            t, ran = self.text[f], self.ran[f]
            code = [i for i, ch in enumerate(t) if not ch.isspace()]
            # characters of code (comments and blanks out: the minified piece's characters, by position)
            no_comments = rjsmin.jsmin(t, keep_bang_comments=False)
            lines_never = [n + 1 for n, (a, b) in enumerate(self.line_spans(t))
                           if t[a:b].strip() and not any(ran[a:b]) and not t[a:b].strip().startswith(("//", "/*", "*"))]
            out["files"][f] = {"chars": len(t), "code_chars_min": len(no_comments),
                               "ran_chars": sum(ran[i] for i in code), "code_chars": len(code),
                               "lines_never_ran": lines_never}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1)

    @staticmethod
    def line_spans(t: str):
        a = 0
        for line in t.split("\n"):
            yield a, a + len(line)
            a += len(line) + 1


class Recorder:
    def __init__(self, dist: str, out: str, notebooks: list[str], quick: bool, coverage: bool = False) -> None:
        self.dist, self.out, self.quick = dist, out, quick
        self.cov = Coverage() if coverage else None
        self.notebooks = notebooks
        hulls = sorted(glob.glob(os.path.join(dist, "huelle", "*", "lesen.html")))
        self.hull = os.path.basename(os.path.dirname(hulls[-1]))
        self.data: dict[str, dict] = {}
        os.makedirs(os.path.join(out, "img"), exist_ok=True)

    def url(self, port: int, nb: str, lang: str, page: str) -> str:
        v = load_json(os.path.join(self.dist, "inhalt", nb, "aktuell.json"))["v"]
        return f"http://leser.test:{port}/huelle/{self.hull}/lesen.html?nb={nb}&v={v}&lang={lang}#{page}"

    def shot(self, target, key: str) -> str:
        name = re.sub(r"[^A-Za-z0-9_.-]+", "_", key) + ".png"
        target.screenshot(path=os.path.join(self.out, "img", name))
        return name

    def open_page(self, ctx, url: str):
        pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
        errors: list[str] = []
        pg.on("pageerror", lambda e: errors.append(str(e)[:200]))
        if self.cov:
            pg._cov_cdp = self.cov.start(ctx, pg)
        pg.goto(url, wait_until="load")
        pg.wait_for_function(READY_JS, timeout=20000)
        pg.add_style_tag(content=STILL)
        pg.wait_for_timeout(300)
        settle(pg)
        relayout(pg)
        return pg, errors

    def chapter_count(self, ctx, port: int, nb: str) -> int:
        pg, _ = self.open_page(ctx, self.url(port, nb, "de", "k1"))
        n = pg.evaluate("() => document.querySelectorAll('.l-toc > li:not(.l-neben-li):not(.l-trenn)').length")
        pg.close()
        return n

    def record_pages(self, browser, port: int, nb: str, lang: str, width: str, theme: str) -> None:
        w, h = WIDTHS[width]
        phone = width == "phone"
        ctx = self.context(browser, w, h, phone, theme, lang)
        pages = [f"k{i}" for i in range(1, self.chapter_count(ctx, port, nb) + 1)] + ["fazit", "quellen"]
        for page in pages + ([] if phone else ["einf"]):
            key = f"{nb}/{lang}/{width}/{theme}/{page}"
            pg, errors = self.open_page(ctx, self.url(port, nb, lang, "k1" if page == "einf" else page))
            if page == "einf":
                pg.locator(".l-toc > li.l-neben-li").first.click()
                relayout(pg)
            reached = pg.evaluate("() => location.hash")
            pg.evaluate("() => window.scrollTo(0, 0)")
            settle(pg)
            text = pg.evaluate(TEXT_JS)
            self.data[key] = {"text": text, "md5": md5(text), "img": self.shot(pg, key), "errors": errors,
                              "hash": reached, "layout": pg.evaluate(LAYOUT_JS)}
            self.close(pg, nb)
        ctx.close()

    def record_tasks(self, browser, port: int, nb: str, width: str) -> None:
        w, h = WIDTHS[width]
        phone = width == "phone"
        ctx = self.context(browser, w, h, phone, "dark", "de")
        pages = [f"k{i}" for i in range(1, self.chapter_count(ctx, port, nb) + 1)]
        for page in pages:
            pg, errors = self.open_page(ctx, self.url(port, nb, "de", page))
            for task in pg.evaluate(TASKS_JS):
                key = f"{nb}/de/{width}/dark/{page}/task-{task}"
                sel = f'.nbrw-task[data-task="{task}"]'
                loc = pg.locator(sel)
                loc.scroll_into_view_if_needed()
                steps = [("opened", pg.evaluate(TASK_TEXT_JS, task))]
                answers = pg.evaluate(ANSWERS_JS, task)
                inputs = pg.locator(sel + " input.nbrw-input")
                if answers and inputs.count():
                    inputs.nth(0).fill("%g" % (answers[0] + 1))
                    for i in range(1, min(inputs.count(), len(answers))):
                        inputs.nth(i).fill(f"{answers[i]:g}")
                    pg.locator(sel + " .nbrw-check").first.click()
                    pg.wait_for_timeout(400)
                    steps.append(("wrong answer", pg.evaluate(TASK_TEXT_JS, task)))
                sol = pg.locator(sel + " .nbrw-solbtn")
                for n in range(8):
                    hint = pg.locator(sel + " .nbrw-hintbtn")
                    if sol.count() and sol.first.is_visible():
                        break                       # all hints seen: the solution button is there
                    if not hint.count() or not hint.first.is_visible() or not hint.first.is_enabled():
                        break
                    hint.first.click()
                    pg.wait_for_timeout(300)
                    steps.append((f"hint {n + 1}", pg.evaluate(TASK_TEXT_JS, task)))
                if sol.count() and sol.first.is_visible():
                    sol.first.click()
                    pg.wait_for_timeout(400)
                    steps.append(("solution", pg.evaluate(TASK_TEXT_JS, task)))
                settle(pg)
                text = "\n\n".join(f"[{s}]\n{t}" for s, t in steps)
                self.data[key] = {"text": text, "md5": md5(text), "img": self.shot(loc, key), "errors": list(errors),
                                  "steps": [s for s, _ in steps]}
            self.close(pg, nb)
        ctx.close()

    def close(self, pg, nb: str) -> None:
        if self.cov:
            self.cov.take(pg._cov_cdp, nb, self.hull)
        pg.close()

    @staticmethod
    def context(browser, w: int, h: int, phone: bool, theme: str, lang: str):
        ctx = browser.new_context(viewport={"width": w, "height": h}, locale="de-DE" if lang == "de" else "en-GB",
                                  is_mobile=phone, has_touch=phone, color_scheme=theme, reduced_motion="reduce",
                                  device_scale_factor=1)
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(
            ("http://leser.test", "data:", "blob:")) else r.abort())
        return ctx

    def run(self) -> None:
        from playwright.sync_api import sync_playwright
        srv = serve(self.dist)
        port = srv.server_address[1]
        combos = [("de", "1366", "dark"), ("de", "phone", "dark")]
        if not self.quick:
            combos = [("de", w, t) for w in WIDTHS for t in ("dark", "light")] + [("en", "1366", "dark")]
        with sync_playwright() as p:
            args = ["--host-resolver-rules=MAP leser.test 127.0.0.1", "--font-render-hinting=none"]
            browser = p.chromium.launch(args=args,
                                        **({"executable_path": CHROME} if CHROME else {}))
            for nb in self.notebooks:
                for lang, width, theme in combos:
                    self.record_pages(browser, port, nb, lang, width, theme)
                for width in ("1366", "phone"):
                    self.record_tasks(browser, port, nb, width)
                print(f"{nb:<16} {len(self.data)} entries so far")
                sys.stdout.flush()
            browser.close()
        srv.shutdown()
        with open(os.path.join(self.out, "manifest.json"), "w", encoding="utf-8") as fh:
            json.dump({"hull": self.hull, "entries": self.data}, fh, indent=1, ensure_ascii=False, sort_keys=True)
        if self.cov:
            self.cov.save(os.path.join(self.out, "coverage.json"))
        tasks = sum("/task-" in k for k in self.data)
        errors = sum(len(e["errors"]) for e in self.data.values())
        print(f"recorded {len(self.data)} entries ({len(self.data) - tasks} pages, {tasks} task runs), "
              f"{errors} page errors")


def pixel_share(a: str, b: str) -> float:
    from PIL import Image, ImageChops
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return 1.0
    diff = ImageChops.difference(ia, ib).convert("L").point(lambda v: 255 if v > 24 else 0)
    return diff.histogram()[255] / float(ia.size[0] * ia.size[1])


def compare(new: str, old: str) -> int:
    a = load_json(os.path.join(old, "manifest.json"))["entries"]
    b = load_json(os.path.join(new, "manifest.json"))["entries"]
    text, img, err = [], [], []
    missing = sorted(set(a) - set(b))
    extra = sorted(set(b) - set(a))
    for k in sorted(set(a) & set(b)):
        if a[k]["md5"] != b[k]["md5"]:
            text.append(k)
        share = pixel_share(os.path.join(old, "img", a[k]["img"]), os.path.join(new, "img", b[k]["img"]))
        if share > PIXEL_LIMIT:
            img.append((k, share))
        if a[k]["errors"] != b[k]["errors"]:
            err.append(k)
    print(f"reader snapshot: {len(a)} entries in base, {len(text)} text differences, {len(img)} picture differences "
          f"(> {PIXEL_LIMIT * 100:.1f} %), {len(err)} page-error differences, {len(missing)} missing, {len(extra)} new")
    for k in text[:20]:
        ta, tb = a[k]["text"], b[k]["text"]
        n = next((i for i, (x, y) in enumerate(zip(ta, tb, strict=False)) if x != y), min(len(ta), len(tb)))
        print("  TEXT", k, f"| base: {ta[max(0, n - 40):n + 60]!r} | now: {tb[max(0, n - 40):n + 60]!r}")
    for k, s in img[:20]:
        print(f"  PICTURE {k} {s * 100:.2f} %")
    for k in err[:20]:
        print("  ERRORS", k, a[k]["errors"][:2], "->", b[k]["errors"][:2])
    for k in missing[:20]:
        print("  MISSING", k)
    for k in extra[:20]:
        print("  NEW", k)
    return 1 if (text or img or err or missing or extra) else 0


def main(argv: list[str]) -> int:
    def opt(flag: str, default: str | None = None) -> str | None:
        return argv[argv.index(flag) + 1] if flag in argv else default

    if not argv or argv[0] not in ("record", "compare"):
        print(__doc__)
        return 2
    dist = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
    nbs = [n for n in (opt("--nb", "") or "").split(",") if n] or sorted(
        os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(dist, "inhalt", "*", "aktuell.json")))
    out = opt("--dir")
    Recorder(dist, out, nbs, "--quick" in argv, "--coverage" in argv).run()
    if argv[0] == "compare":
        return compare(out, opt("--base"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
