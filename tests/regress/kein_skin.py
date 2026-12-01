r"""29.11.2026 (Sase, 01:53: „Es gibt keine Designs oder Skins mehr.“; Werkstatt N) — KEIN SKIN MEHR.
Zählt im Bau die Spuren der Stile (Skins). Ohne Browser, ohne Kernel.
    python3 tests/regress/kein_skin.py [--root .] [--dist dist] [--lab ordner-mit-lab-ipynb]

  K1  Toolkit: keine der Dateien 07-skins.css, 09-skin-controls.css, 00-digi.css, 07-grund.css, 09-controls.css, 16-digi.css
      (die vier letzten waren Ersatz für verlorene D3-Quellen); jede Marke /*@include …*/ hat ihre Datei (assemble.py baut)
  K2  Quellen (toolkit/**, <notebook>/chapters/**, Bauskripte): 0 Treffer für nbskin, skin-controls, data-nbrw-skin,
      __nbApplySkin, 07-skins, 09-skin — Kommentare eingeschlossen (keine toten Verweise)
  K3  Gebaute Vorlage (assemble.template(), mit Lab-Stylesheet) und das Lab-Stylesheet selbst (inject_style): 0 Treffer
  K4  Gebaute Notebooks (<notebook>/*.ipynb: Paketzelle entpackt) und dist/ (Hülle, Inhalt): 0 Treffer
  K5  Lab-Bau (--lab, DIGICHEM_LAB=1): jede .ipynb, Ladung und Paket entpackt: 0 Treffer; der Stil heißt .nbstil, hell an body, dunkel an body.nbdark
Gegenprobe: v1.89 (Hülle 2026-11-28a, mit den Ersatzdateien) ist rot in K1–K5. exit 0 = KEIN SKIN MEHR."""
import sys, os, re, glob, json
HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
ROOT = os.path.abspath(opt("--root", os.path.dirname(os.path.dirname(HERE))))
DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
LAB = opt("--lab")
TK = os.path.join(ROOT, "toolkit")
MUSTER = re.compile(r"nbskin|skin-controls|data-nbrw-skin|__nbApplySkin|07-skins|09-skin")
ALT = ("07-skins.css", "09-skin-controls.css", "00-digi.css", "07-grund.css", "09-controls.css", "16-digi.css")
NBS = ("start", "complex", "sets", "ml", "modeling", "vorlage")
erg = []
def zeile(k, ok, text):
    erg.append(ok); print("  %s  %s  %s" % (k, "OK  " if ok else "ROT ", text), flush=True)
def treffer(text):
    return [m.start() for m in MUSTER.finditer(text)]
def zeig(text, i):
    return text[max(0, i - 50):i + 40].replace("\n", " ")

# K1
da = [f for f in ALT if os.path.exists(os.path.join(TK, "css", f))]
sys.path.insert(0, TK)
try:
    import assemble
    tpl = assemble.template()
    bau = None
except SystemExit as e:
    tpl, bau = "", str(e)
zeile("K1", not da and bau is None, "alte Stil-Dateien im Toolkit: %s; assemble.py: %s" % (da or "keine", bau or "baut"))

# K2
quellen = []
for pat in ("toolkit/**/*", "*/chapters/**/*", "*/build_*.py", "build_all.sh"):
    quellen += [f for f in glob.glob(os.path.join(ROOT, pat), recursive=True)
                if os.path.isfile(f) and re.search(r"\.(py|css|js|txt|html|in|sh|json)$", f) and "__pycache__" not in f]
hits = []
for f in sorted(set(quellen)):
    t = open(f, encoding="utf-8", errors="replace").read()
    for i in treffer(t)[:1]:
        hits.append("%s (%d×): …%s…" % (os.path.relpath(f, ROOT), len(treffer(t)), zeig(t, i)))
zeile("K2", not hits, "%d Quelldateien, Treffer in %d%s" % (len(set(quellen)), len(hits), (": " + " | ".join(hits[:4])) if hits else ""))

# K3
lab_css = ""
m = re.search(r'css = """\n(<style.*?</style>)""" % DESIGN', tpl, re.S)
if m: lab_css = m.group(1)
t3 = treffer(tpl)
zeile("K3", bool(tpl) and not t3 and bool(lab_css) and not treffer(lab_css),
      "Vorlage %d Zeichen, Lab-Stylesheet %d Zeichen, Treffer %d%s" % (len(tpl), len(lab_css), len(t3), (": …%s…" % zeig(tpl, t3[0])) if t3 else ""))

# K4
import paketzelle
nbs, h4 = 0, []
for nb in NBS:
    for f in glob.glob(os.path.join(ROOT, nb, "*.ipynb")):
        nbs += 1
        cell = "".join(json.load(open(f, encoding="utf-8"))["cells"][1]["source"])
        prog = paketzelle.unpack(cell) or cell
        if treffer(prog): h4.append("%s (%d×)" % (os.path.basename(f), len(treffer(prog))))
dist_n = 0
for f in glob.glob(os.path.join(DIST, "**", "*"), recursive=True):
    if os.path.isfile(f) and re.search(r"\.(html|css|js|json)$", f):
        dist_n += 1
        t = open(f, encoding="utf-8", errors="replace").read()
        if treffer(t): h4.append("%s (%d×)" % (os.path.relpath(f, DIST), len(treffer(t))))
zeile("K4", nbs > 0 and dist_n > 0 and not h4, "%d Notebooks, %d Dateien in dist/, Treffer in %d%s"
      % (nbs, dist_n, len(h4), (": " + ", ".join(h4[:6])) if h4 else ""))

# K5
if LAB:
    labs, h5, stil = sorted(glob.glob(os.path.join(LAB, "**", "*.ipynb"), recursive=True)), [], 0
    import shortcell
    for f in labs:
        cell = "".join(json.load(open(f, encoding="utf-8"))["cells"][1]["source"])
        t = (shortcell.expand(cell) or "") + "\n" + (paketzelle.unpack(cell) or "")     # Ladung _NBZ + Paket, entpackt
        import zlib, base64                       # in der Ladung stehen CSS und JS noch einmal gepackt (zlib + base64)
        t += "\n".join(zlib.decompress(base64.b64decode(z)).decode("utf-8", "replace")
                       for z in re.findall(r'b64decode\("([A-Za-z0-9+/=]{200,})"\)', t))
        if treffer(t): h5.append("%s (%d×)" % (os.path.relpath(f, LAB), len(treffer(t))))
        stil += ("nbstil" in t and "body.nbdark{--grund:#101318" in t and "--nbs-surf:var(--flaeche)" in t)
    zeile("K5", bool(labs) and not h5 and stil == len(labs),
          "%d Lab-Notebooks, mit Stil .nbstil + Tokens hell/dunkel: %d, Treffer in %d%s"
          % (len(labs), stil, len(h5), (": " + ", ".join(h5[:6])) if h5 else ""))
ok = all(erg)
print("KEIN SKIN MEHR:", "OK" if ok else "ROT (%d von %d)" % (erg.count(False), len(erg)))
sys.exit(0 if ok else 1)
