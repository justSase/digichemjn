r"""29.11.2026 (Sase, 04:48: „Hell und Dunkel folgen immer der Umgebung. Dann braucht es im Notebook keinen eigenen Schalter
mehr.“; Werkstatt N, Runde 4) — KEIN SCHALTER MEHR.
    python3 tests/regress/kein_schalter.py [--root .] [--dist dist] [--lab ordner-mit-lab-ipynb]

  T1  Quellen (toolkit/js, css, chapter_template.py, de.txt): kein Knopf ◐ (.nbtheme), keine Taste D „light / dark“, keine
      Einstellung/kein Favorit hell/dunkel, keine gespeicherte Wahl (digichemjn.theme.v1, themepick, setThemePref), kein
      apply-theme an JupyterLab; im Leser keine Zeile „Erscheinung“, kein thSet, kein {digiThema} an die App
  T2  Die Erkennung nbUmgebung() steht im Leser (reader/14-appearance.js); die Kopien in 02-loading.js und 15-rail-theme.js
      gingen mit dem Lab-Dokument (Sase 24.12.)
  T3  nbUmgebung() an nachgebauten Seiten (Chromium, je Datei): JupyterLab/Lite/Notebook 7 (body[data-jp-theme-light]),
      Elternseite eines iframes (JupyterLab-Ausgabe), VS Code (Klassen und --vscode-editor-background), Colab (html[theme],
      --colab-primary-surface-color), System (prefers-color-scheme hell/dunkel), Vorrang (Jupyter vor VS Code vor Colab
      vor System) — 2 × 17 Fälle je Datei, das System jeweils gegenteilig gestellt
  T4  Gebaute Notebooks (Paket entpackt) und dist/ (reader.*.js, lesen.html): kein Knopf, keine Zeile „Erscheinung“, kein thSet
  T5  Bau mit Ladung (--lab, Ladung entpackt): kein Knopf ◐, keine Taste D
Gegenprobe: der Stand von heute Nacht (v1.89 „ein Stil“, bau/v189s) ist rot in T1, T2, T3, T4, T5. exit 0 = KEIN SCHALTER MEHR."""
import sys, os, re, glob, json, zlib, base64
HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
ROOT = os.path.abspath(opt("--root", os.path.dirname(os.path.dirname(HERE))))
DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
LAB = opt("--lab")
TK = os.path.join(ROOT, "toolkit")
sys.path.insert(0, TK)
erg = []
def zeile(k, ok, text):
    erg.append(ok); print("  %s  %s  %s" % (k, "OK  " if ok else "ROT ", text), flush=True)
def lies(rel):
    try: return open(os.path.join(TK, rel), encoding="utf-8").read()
    except Exception: return ""

# Muster eines Schalters (Quelltext und Bau)
LAB_MUSTER = [r'class="nbbtn nbtheme"', r"\.nbbtn\.nbtheme", r"'light / dark'", r"digichemjn\.theme\.v1", r"themepick",
              r"setThemePref", r"apply-theme", r"\['auto', 'as JupyterLab'"]
LESER_MUSTER = [r"w\('erscheinung'\)", r"function thSet", r"anApp\(\{ digiThema", r"erscheinung: '"]
def treffer(text, muster):
    return [m for m in muster if re.search(m, text)]

# T1
t1 = []
for rel in sorted(glob.glob(os.path.join(TK, "reader", "js", "*", "*.js")) + glob.glob(os.path.join(TK, "css", "*.css"))
                  + [os.path.join(TK, "chapter_template.py"), os.path.join(TK, "de.txt")]):
    t = open(rel, encoding="utf-8").read()
    t = "\n".join(l for l in t.split("\n") if not re.match(r"\s*(//|#|/\*|\*)", l))     # Kommentarzeilen zählen nicht
    h = treffer(t, LAB_MUSTER + LESER_MUSTER) + (["nbtheme"] if "nbtheme" in t else [])
    if h: t1.append("%s: %s" % (os.path.relpath(rel, TK), ", ".join(sorted(set(h)))))
zeile("T1", not t1, "Quellen mit Schalter: %d%s" % (len(t1), (" — " + " | ".join(t1[:5])) if t1 else ""))

# T2
def schnipsel(text):
    m = re.search(r"// >>> umgebung.*?// <<< umgebung", text, re.S)
    return "\n".join(l.strip() for l in m.group(0).split("\n")) if m else None
S = {f: schnipsel(lies("reader/js/" + f)) for f in ("reader/14-appearance.js",)}
fehlt = [f for f, s in S.items() if not s]
zeile("T2", not fehlt, "nbUmgebung im Leser: %s" % ("fehlt" if fehlt else "da"))

# T3
FAELLE = [  # (name, body-Attribute, body-Klasse, html-Attribute, html-style, erwartet; None = System)
    ("Jupyter hell", {"data-jp-theme-light": "true"}, "", {}, "", "light"),
    ("Jupyter dunkel", {"data-jp-theme-light": "false"}, "", {}, "", "dark"),
    ("VS Code dunkel", {}, "vscode-body vscode-dark", {}, "", "dark"),
    ("VS Code hell", {}, "vscode-body vscode-light", {}, "", "light"),
    ("VS Code Kontrast", {}, "vscode-high-contrast", {}, "", "dark"),
    ("VS Code Kontrast hell", {}, "vscode-high-contrast-light", {}, "", "light"),
    ("VS Code nur Farbe dunkel", {}, "", {}, "--vscode-editor-background:#1e1e1e", "dark"),
    ("VS Code nur Farbe hell", {}, "", {}, "--vscode-editor-background:#ffffff", "light"),
    ("Colab dunkel", {}, "", {"theme": "dark"}, "", "dark"),
    ("Colab hell", {}, "", {"theme": "light"}, "", "light"),
    ("Colab nur Farbe dunkel", {}, "", {}, "--colab-primary-surface-color:#1f1f1f", "dark"),
    ("Vorrang Jupyter vor VS Code", {"data-jp-theme-light": "true"}, "vscode-dark", {}, "", "light"),
    ("Vorrang VS Code vor Colab", {}, "vscode-light", {"theme": "dark"}, "", "light"),
    ("Vorrang Colab vor System", {}, "", {"theme": "light"}, "", "light"),
    ("System", {}, "", {}, "", None),
    ("iframe: Elternseite Jupyter dunkel", "IFRAME", "", {}, "", "dark"),
    ("iframe: Elternseite Jupyter hell", "IFRAME-HELL", "", {}, "", "light"),
]
t3_fehler, t3_n = [], 0
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as P:
        br = P.chromium.launch()
        for f, s in S.items():
            if not s: t3_fehler.append("%s: keine Erkennung" % f); continue
            code = "window.__nbU = (function(){\n%s\nreturn nbUmgebung; })(); 0" % s   # „; 0“: sonst ruft Playwright die Funktion auf
            for sys_ in ("light", "dark"):
                ctx = br.new_context(color_scheme=sys_); pg = ctx.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
                for name, battr, bcls, hattr, hstyle, soll in FAELLE:
                    if battr in ("IFRAME", "IFRAME-HELL"):
                        wert = "false" if battr == "IFRAME" else "true"
                        pg.set_content("<html><body data-jp-theme-light='%s'><iframe id='f'></iframe></body></html>" % wert)
                        fr = pg.frame_locator("#f")
                        pg.evaluate("""(c) => { var d = document.getElementById('f').contentDocument; d.open();
                            d.write('<html><body><p>x</p></body></html>'); d.close();
                            d.defaultView.eval(c); }""", code)
                        ist = pg.evaluate("() => { var w = document.getElementById('f').contentWindow; return w.__nbU(w); }")
                    else:
                        ha = "".join(" %s='%s'" % kv for kv in hattr.items()) + (" style='%s'" % hstyle if hstyle else "")
                        ba = "".join(" %s='%s'" % kv for kv in battr.items()) + (" class='%s'" % bcls if bcls else "")
                        pg.set_content("<html%s><body%s><p>x</p></body></html>" % (ha, ba))
                        pg.evaluate(code)
                        ist = pg.evaluate("() => window.__nbU(window)")
                    s_ = soll or sys_
                    t3_n += 1
                    if ist != s_: t3_fehler.append("%s, System %s: %s statt %s" % (f, sys_, ist, s_))
                ctx.close()
        br.close()
except Exception as e:
    t3_fehler.append("Browser: %r" % (e,))
zeile("T3", t3_n > 0 and not t3_fehler, "%d Fälle (%d Datei × 2 Systeme × %d), falsch %d%s"
      % (t3_n, len(S), len(FAELLE), len(t3_fehler), (" — " + " | ".join(t3_fehler[:4])) if t3_fehler else ""))

# T4
import paketzelle
h4, nbs = [], 0
for nb in ("notebooks/start-here", "notebooks/complex-numbers", "notebooks/sets", "notebooks/ml-llm-ai", "notebooks/intro-modeling",
           "notebooks/vorlage"):
    for f in glob.glob(os.path.join(ROOT, nb, "*.ipynb")):
        nbs += 1
        cell = "".join(json.load(open(f, encoding="utf-8"))["cells"][1]["source"])
        prog = paketzelle.unpack(cell) or cell
        h = treffer(prog, LESER_MUSTER + [r'class="nbbtn nbtheme"'])
        if h: h4.append("%s: %s" % (os.path.basename(f), ", ".join(h)))
dn = 0
for f in glob.glob(os.path.join(DIST, "huelle", "*", "*")):
    if re.search(r"\.(js|html)$", f):
        dn += 1
        h = treffer(open(f, encoding="utf-8", errors="replace").read(), LESER_MUSTER)
        if h: h4.append("%s: %s" % (os.path.relpath(f, DIST), ", ".join(h)))
zeile("T4", nbs > 0 and dn > 0 and not h4, "%d Notebooks, %d Dateien der Hülle, Treffer in %d%s"
      % (nbs, dn, len(h4), (" — " + " | ".join(h4[:4])) if h4 else ""))

# T5
if LAB:
    import shortcell
    labs, h5, mit = sorted(glob.glob(os.path.join(LAB, "**", "*.ipynb"), recursive=True)), [], 0
    for f in labs:
        cell = "".join(json.load(open(f, encoding="utf-8"))["cells"][1]["source"])
        t = (shortcell.expand(cell) or "") + "\n" + (paketzelle.unpack(cell) or "")
        t += "\n".join(zlib.decompress(base64.b64decode(z)).decode("utf-8", "replace")
                       for z in re.findall(r'b64decode\("([A-Za-z0-9+/=]{200,})"\)', t))
        h = treffer(t, [r'class="nbbtn nbtheme"', r"'light / dark'", r"apply-theme", r"digichemjn\.theme\.v1"])
        if h: h5.append("%s: %s" % (os.path.relpath(f, LAB), ", ".join(h)))
        mit += "nbUmgebung" in t
    zeile("T5", bool(labs) and not h5, "%d Notebooks mit Ladung (nbUmgebung in %d), Treffer in %d%s"
          % (len(labs), mit, len(h5), (" — " + " | ".join(h5[:4])) if h5 else ""))
ok = all(erg)
print("KEIN SCHALTER MEHR:", "OK" if ok else "ROT (%d von %d)" % (erg.count(False), len(erg)))
sys.exit(0 if ok else 1)
