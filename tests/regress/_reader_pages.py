"""Shared by reader_inline_math.py, reader_sources.py and reader_tour.py: the built packages behind a small server, the reader opened as
a guest (host leser.test: every chapter open), one page after the other. Options: --dist DIR, --nb a,b."""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SIZES = {"laptop": (1366, 768), "monitor": (1920, 1080), "gross": (2560, 1440), "handy": (390, 844)}


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
NBS = opt("--nb", "complex-numbers,sets,intro-modeling,ml-llm-ai,start-here,vorlage").split(",")


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=DIST))
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


def launch(p):
    return p.chromium.launch(executable_path=os.environ.get("DIGICHEM_CHROME") or None, args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])


def address(port, nb, lang="de", host="leser.test"):
    with open(os.path.join(DIST, "inhalt", nb, "aktuell.json"), encoding="utf-8") as fh:
        v = json.load(fh)["v"]
    hull = opt("--hull", sorted(os.listdir(os.path.join(DIST, "huelle")))[-1])
    return "http://%s:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (host, port, hull, nb, v, lang)


def context(browser, size, theme="light"):
    w, h = SIZES[size]
    phone = size == "handy"
    return browser.new_context(viewport={"width": w, "height": h}, color_scheme=theme, locale="de-DE", is_mobile=phone, has_touch=phone)


def ready(pg):
    pg.wait_for_function("()=>!!window.__nbReader && !!document.querySelector('.l-app[data-bereit]')", timeout=60000)


def pages(nbs, sizes, lang="de"):
    """(notebook, size, page id, playwright page) for every page of every notebook."""
    from playwright.sync_api import sync_playwright
    port = serve()
    with sync_playwright() as p:
        b = launch(p)
        for size in sizes:
            for nb in nbs:
                cx = context(b, size)
                cx.add_init_script("try{localStorage.setItem('digichemjn.%s.reader.tour','1')}catch(e){}" % nb)      # no tour here
                pg = cx.new_page()
                pg.goto(address(port, nb, lang))
                ready(pg)
                pg.wait_for_timeout(300)
                for page in pg.evaluate("()=>[...document.querySelectorAll('.l-seite')].map(s=>s.getAttribute('data-seite'))"):
                    pg.evaluate("s=>__nbReader.geh(s)", page)
                    pg.wait_for_timeout(120)
                    yield nb, size, page, pg
                cx.close()
        b.close()
