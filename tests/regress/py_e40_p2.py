"""E40 P2 (2026-10-27, Python) — IM LESER STEHT, WAS IM LESER GEHT: Code-Aufgaben ohne Kernel-Anleitung.
    python3 tests/regress/py_e40_p2.py [--dist dist] [--nb sets] [--ipynb <Download.ipynb>] [--no-lab] [--shot bild.png]

Auftrag E40 P2: Im Leser stand die Kernel-Anleitung („Copy into a new cell … pruefe() checks it in the kernel“). Im Leser gilt:
„▶ Im Fenster ausführen prüft deine Lösung und zählt im Fortschritt.“ Die Kernel-Anleitung nur als Rückfall, wenn Python im
Fenster nicht verfügbar ist (Meldung T.pyoff in 20-reader.js, gab es schon).
  W1  Paketdatei lesefassung.<en|de>.html: jede Code-Aufgabe mit Fenster-Prüfung (data-check) trägt den Satz des Lesers
      (en „Run in the window“ + „progress“, de „Im Fenster ausführen“ + „Fortschritt“), keine trägt „kernel/Kernel“
  W2  lesen.html (Chromium, http, en + de): Deckblatt → ▶ → Dokument; sichtbarer Text der Code-Aufgaben und die Lesezeile
      ohne „kernel/Kernel“; der Satz der offenen Aufgabe t1 wie W1
  W3  Rückfall: Pyodide gesperrt (jede Anfrage mit „pyodide“ abgebrochen) → ▶ an t1 → die Meldung sagt, wie es im Notebook
      geht: Code in eine neue Zelle, prüfen mit pruefe("t1", …) (en „new cell“, de „neue Zelle“)
  W4  JupyterLab (eigener Server, ohne DIGICHEM_LAB): die Download-.ipynb, Run All → Leser im Rahmen → ▶ → Dokument:
      Code-Aufgaben + Lesezeile („Notebook version“) ohne „kernel/Kernel“; Rückfall wie W3 (jsDelivr gesperrt)
Gegenprobe v1.85: W1, W2, W4 rot (Kernel-Anleitung im Satz bzw. in der Notebook-Zeile); W3 grün = Wächter (die Meldung).
Besitzer: Python."""
import sys, os, re, json, glob, time, shutil, threading, functools, http.server, socketserver
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
a = sys.argv[1:]
DIST = os.path.abspath(a[a.index("--dist") + 1] if "--dist" in a else os.path.join(HERE, "..", "..", "dist"))
NB = a[a.index("--nb") + 1] if "--nb" in a else "sets"      # n2 (27.12.2026): vorher vorlage; ihr Satz nennt seit 1.94 keinen Fortschritt
IPYNB = a[a.index("--ipynb") + 1] if "--ipynb" in a else next((x for x in a if x.endswith(".ipynb")), None)
IPYNB = os.path.abspath(IPYNB) if IPYNB else None
SHOT = a[a.index("--shot") + 1] if "--shot" in a else None
NO_LAB = "--no-lab" in a
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"
KERNEL = re.compile(r"kernel", re.I)
WANT = {"en": ("Run in the window", "progress"), "de": ("Im Fenster ausführen", "Fortschritt")}      # W1: der Satz im Markup (Paketdatei)
# R4 (22.11.2026, neuer Leser): im Leser steht unter jeder Programmieraufgabe „Python läuft in deinem Browser …“ und der Knopf
# „Ausführen und prüfen“; die Lesezeile (.nbread-line) und der Satz .nbrw-copytxt sind nicht mehr sichtbar (behauptete bisher:
# sichtbarer Satz WANT und Lesezeile mit „Webfassung“/„Notebook version“)
WANT_LESER = {"en": ("Python runs in your browser", "Run and check"), "de": ("Python läuft in deinem Browser", "Ausführen und prüfen")}
FALL = {"en": "new cell", "de": "neue Zelle"}
rows, fails = [], []


def row(n, ok, det, info=False):
    rows.append("%-34s %s  %s" % (n, "INFO" if info else ("ok  " if ok else "RED "), det))
    print(rows[-1]); sys.stdout.flush()
    if not ok and not info:
        fails.append(n)


def serve(root):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *x): pass
    s = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def text(h):
    import html
    return html.unescape(re.sub(r"<[^>]+>", "", h))


def w1(v):
    for lang in ("en", "de"):
        f = open(os.path.join(DIST, "inhalt", NB, v, "lesefassung.%s.html" % lang), encoding="utf-8").read()
        boxes = re.findall(r"<div class='nbrw-copy'[^>]*>.*?</div>", f, re.S)
        withchk = [b for b in boxes if "data-check=" in b]
        sents = [text(m) for b in withchk for m in re.findall(r"<span class='nbrw-copytxt'>(.*?)</span>", b, re.S)]
        bad = [s for s in sents if KERNEL.search(s) or not all(w in s for w in WANT[lang])]
        # R5 (23.11.2026): JEDE Code-Aufgabe nimmt ihre Prüfung mit (behauptete bisher: mindestens eine — Sets Code 6 hatte keine,
        # im Fenster blieb sie nach richtiger Lösung offen)
        ok = bool(withchk) and len(withchk) == len(boxes) and len(sents) == len(withchk) and not bad
        row("W1 %s Paketdatei" % lang, ok, "%d Code-Aufgaben, %d mit Fenster-Prüfung · %s" % (
            len(boxes), len(withchk), ("Satz %r" % sents[0][:90]) if not bad and sents else "abweichend %r" % (bad or ["—"])[0][:110]))


# sichtbarer Text der Code-Aufgaben + Lesezeile (im Dokument nach ▶); dazu der Satz von t1
VIS = r"""() => {
  var vis = function (e) { var b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
  var c = [].filter.call(document.querySelectorAll('.nbrw-copy'), vis).map(function (e) { return e.innerText; });
  var l = document.querySelector('.nbrw-copy[data-task=t1] .l-notiz-klein');      // R4 (behauptete bisher: .nbread-line)
  var s = document.querySelector('.nbrw-copy[data-task=t1]');                      // R4 (behauptete bisher: .nbrw-copytxt)
  return {codes: c, line: l && vis(l) ? l.innerText : null, t1: s && vis(s) ? s.innerText : null,
          all: document.body.innerText}; }"""
FB = r"""() => { var e = document.querySelector('.nbrw-copy[data-task=t1] .nbrw-runst'); return e ? e.innerText : null; }"""


def check_reader(fr, lang, where, line_word):
    s = fr.evaluate(VIS)
    hits = [t for t in s["codes"] + [s["line"] or ""] if KERNEL.search(t)]
    t1 = s["t1"] or ""
    ok = bool(s["codes"]) and not hits and all(w in t1 for w in WANT_LESER[lang]) and bool(s["line"]) and WANT_LESER[lang][0] in s["line"]
    elsewhere = sorted(set(m.strip() for m in re.findall(r"[^\n]{0,50}kernel[^\n]{0,50}", s["all"], re.I)))
    row("%s %s Leser" % (where, lang), ok, "%d Code-Aufgaben sichtbar · t1 %r · Zeile %r%s" % (
        len(s["codes"]), t1[:80], (s["line"] or "—")[:90], (" · KERNEL in %r" % hits[0][:100]) if hits else ""))
    if elsewhere:
        row("%s %s anderswo" % (where, lang), True, "„kernel“ außerhalb der Code-Aufgaben: %r" % elsewhere[:3], info=True)


# R5 (23.11.2026): zur Seite der Code-Aufgabe t1 (ML: Kapitel 3 — behauptete bisher: immer Kapitel 1)


def fallback(fr, lang, where):
    fr.click(".nbrw-copy[data-task=t1] .nbrw-run")
    t = None
    t0 = time.time()      # the reader tries three times more (after 2, 5 and 12 s, reader_python_loading.py), then it says so; 28.12.2026: 15 s were too short
    for _ in range(300):
        time.sleep(0.25)
        t = fr.evaluate(FB) or ""
        if "pruefe(" in t:
            break
    ok = "pruefe(\"t1\"" in t and FALL[lang] in t
    row("%s %s Rückfall" % (where, lang), ok, "Pyodide gesperrt, nach %.0f s → %r" % (time.time() - t0, (t or "—")[:150]))


def w2_w3(v):
    hull = sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]
    tv = os.path.basename(os.path.dirname(hull))
    s = serve(DIST); port = s.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        for lang in ("en", "de"):
            pg = b.new_page(viewport={"width": 1400, "height": 900})
            pg.route(lambda u: "pyodide" in u, lambda r: r.abort())
            pg.goto("http://127.0.0.1:%d/huelle/%s/lesen.html?nb=%s&v=%s&lang=%s" % (port, tv, NB, v, lang))
            pg.wait_for_function("() => document.documentElement.getAttribute('data-nbl') !== 'laden'", timeout=30000)
            pg.wait_for_timeout(800)
            pl = pg.query_selector(".nbrw [data-nbrw-act=play]")
            if pl:
                pl.click(); pg.wait_for_timeout(1200)
            pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=30000)
            pg.evaluate("() => { var e = document.querySelector('.nbrw-copy[data-task=t1]'), s = e && e.closest('.l-seite'); __nbReader.geh(s ? s.getAttribute('data-seite') : 'k1', 'code'); }"); pg.wait_for_timeout(400)
            check_reader(pg, lang, "W2", {"en": "Web version", "de": "Webfassung"}[lang])
            fallback(pg, lang, "W3")
            pg.close()
        b.close()
    s.shutdown()


IDLE = r"""() => { var i = document.querySelector('.jp-NotebookPanel:not(.lm-mod-hidden) .jp-Notebook-ExecutionIndicator');
  return !!(i && i.getAttribute('data-status') === 'idle'); }"""


def w4():
    from playwright.sync_api import sync_playwright
    from lab_keys import ensure_lab
    os.environ.pop("DIGICHEM_LAB", None)                  # der Leser, nicht das Lab-Dokument
    base, root = ensure_lab("http://127.0.0.1:1")
    path = IPYNB or __import__("nbpick").resolve(NB)
    name = "w4_%d.ipynb" % (int(time.time()) % 100000)
    shutil.copy(path, os.path.join(root, name))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={"width": 1400, "height": 900})
        pg = ctx.new_page()
        pg.route(lambda u: "pyodide" in u, lambda r: r.abort())
        pg.goto(base + "/lab/tree/" + name + "?reset")
        pg.wait_for_selector(".jp-NotebookPanel:not(.lm-mod-hidden) .jp-Cell", state="attached", timeout=90000)
        if pg.query_selector(".jp-Dialog"):
            pg.keyboard.press("Enter")
        pg.wait_for_function(IDLE, timeout=90000); pg.wait_for_timeout(800)
        pg.click(".lm-DockPanel .lm-TabBar-tab.lm-mod-current"); pg.keyboard.press("Escape")
        pg.click(".lm-MenuBar-item:has(.lm-MenuBar-itemLabel:text-is('Run'))")
        pg.locator(".lm-Menu-item:has(.lm-Menu-itemLabel:text-is('Run All Cells'))").first.click()
        fr = None
        for _ in range(240):
            pg.wait_for_timeout(250)
            el = pg.query_selector(".jp-NotebookPanel:not(.lm-mod-hidden) .jp-OutputArea iframe[data-digichemjn-rahmen]")
            fr = el.content_frame() if el else None
            if fr and fr.query_selector(".l-app[data-bereit]"):         # R4 (behauptete bisher: ▶ des Deckblatts)
                break
        if not (fr and fr.query_selector(".l-app[data-bereit]")):
            row("W4 en Leser", False, "kein Leser im Rahmen nach Run All (Lab-Dokument? %s)"
                % bool(pg.query_selector(".jp-NotebookPanel:not(.lm-mod-hidden) .nbfeed")))
            b.close(); return
        fr.evaluate("() => { var e = document.querySelector('.nbrw-copy[data-task=t1]'), s = e && e.closest('.l-seite'); __nbReader.geh(s ? s.getAttribute('data-seite') : 'k1', 'code'); }"); pg.wait_for_timeout(1500)
        check_reader(fr, "en", "W4", "Notebook version")
        if SHOT:
            fr.evaluate("() => { var e = document.querySelector('.nbrw-copy[data-task=t1]'); if (e) e.scrollIntoView({block: 'center'}); }")
            pg.wait_for_timeout(600)
        fallback(fr, "en", "W4")
        if SHOT:
            pg.wait_for_timeout(400); pg.screenshot(path=SHOT)
        b.close()


def main():
    v = json.load(open(os.path.join(DIST, "inhalt", NB, "aktuell.json")))["v"]
    w1(v)
    w2_w3(v)
    if not NO_LAB:
        w4()
    print("PY-E40-P2 OK" if not fails else "FAILURES: " + ", ".join(fails))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
