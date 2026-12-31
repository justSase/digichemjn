"""Notebooks and reader: no private address anywhere, and the download cell stays short (track T, package 4, 27.12.2026).

Successor of the parts of tests/test_ohne_konto.py and tests/regress/py_e26_short.py that still apply after the reader
R4 and the end of the Lab document (both retired to tests/alt/). test_ohne_konto Q1 still walked the old folders
vorlage/, complex/, modeling/: since the move to notebooks/<id>/ it only looked at toolkit/.

    python3 tests/regress/notebook_privacy.py [--dist dist]
  P1  no e-mail address in the sources (toolkit/, notebooks/: .py .txt .toml .js .css .md .html), in the built .ipynb
      (the code cell and the unpacked package) and in dist/inhalt (reading versions, daten.json, meta.json)
  P2  no contact line (nbcontact) and no mailto: in the sources, the .ipynb and dist/inhalt
  P3  every code cell of a built .ipynb has at most 24 lines (PyCharm ignores source_hidden: py_e26_short L1)
An address is never printed (replaced before output). exit 0 = NOTEBOOK PRIVACY OK."""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
MAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[a-z]{2,}")
fails = []


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", MAIL.sub("<address>", str(detail))[:160]))
    if not ok:
        fails.append(name)


def mails(text):
    """Addresses, without Python's matrix product (K@np.array)."""
    return [m for m in MAIL.findall(text) if not m.split("@")[1].startswith(("np.", "torch.", "jnp."))]


texts = {}
for top in ("toolkit", "notebooks"):
    for dp, _, fn in os.walk(os.path.join(ROOT, top)):
        for f in fn:
            if f.endswith((".py", ".txt", ".toml", ".js", ".css", ".md", ".html")):
                texts[os.path.relpath(os.path.join(dp, f), ROOT)] = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
nb_files = sorted(glob.glob(os.path.join(ROOT, "notebooks", "*", "*_v*.ipynb")))
long_cells = []
try:
    import paketzelle
except ImportError:
    paketzelle = None
for p in nb_files:
    nb = json.load(open(p, encoding="utf-8"))
    for i, c in enumerate(nb["cells"]):
        src = "".join(c["source"])
        texts["%s cell %d" % (os.path.basename(p), i)] = src
        if c["cell_type"] == "code":
            if src.count("\n") + 1 > 24:
                long_cells.append("%s cell %d: %d lines" % (os.path.basename(p), i, src.count("\n") + 1))
            if paketzelle and "_NBP" in src:
                texts["%s package" % os.path.basename(p)] = paketzelle.unpack(src) or ""
for p in glob.glob(os.path.join(DIST, "inhalt", "*", "*", "*")):
    if p.endswith((".html", ".json")):
        texts[os.path.relpath(p, DIST)] = open(p, encoding="utf-8", errors="replace").read()
hits = ["%s (%d)" % (k, len(mails(t))) for k, t in texts.items() if mails(t)]
row("P1", not hits and nb_files, "%d texts (%d .ipynb), addresses in %d%s" % (len(texts), len(nb_files), len(hits),
    (": " + ", ".join(hits[:5])) if hits else ""))
contact = [k for k, t in texts.items() if "nbcontact" in t or "mailto:" in t]
row("P2", not contact, "contact line or mailto: in %d%s" % (len(contact), (": " + ", ".join(contact[:5])) if contact else ""))
row("P3", not long_cells and nb_files, "%d notebooks, code cells over 24 lines: %d%s" % (len(nb_files), len(long_cells),
    (": " + ", ".join(long_cells[:4])) if long_cells else ""))
print("NOTEBOOK PRIVACY OK" if not fails else "NOTEBOOK PRIVACY RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
