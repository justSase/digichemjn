"""A translated notebook still finds the reader's function (track T, 27.12.2026).

    python3 tests/regress/i18n_names.py
N1  toolkit/i18n.py: a word of the table is translated as text, but not as a name: g.get("sum"), PAL["sum"], {"sum": …}
N2  no notebook: in every chapter, each name looked up is still the English literal after translation
exit 0 = I18N NAMES OK. Found with the introduction ("absorbance" became "Absorbanz", the German check refused every solution) and
with Sets (PAL["sum"] became PAL["Summe"], every German figure was gone)."""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
import i18n  # noqa: E402

fails = []


def row(name, ok, detail):
    print("%-3s %s  %s" % (name, "ok  " if ok else "RED ", detail))
    if not ok:
        fails.append(name)


SRC = 'f = g.get("sum")\nc = PAL["sum"]\nd = {"sum": 1, "x": 2}\nlabel = "sum"\nrows = ["sum", "x"]\n'
WANT = 'f = g.get("sum")\nc = PAL["sum"]\nd = {"sum": 1, "x": 2}\nlabel = _nbL("sum", \'Summe\')\nrows = [_nbL("sum", \'Summe\'), "x"]\n'
out, _ = i18n.apply(SRC, {"sum": "Summe"})
row("N1", out == WANT, "text translated, names kept" if out == WANT else repr(out))
names, bad = 0, []
for path in sorted(glob.glob(os.path.join(ROOT, "notebooks", "*", "chapters", "*.py"))):
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    with open(os.path.join(os.path.dirname(path), "de.txt"), encoding="utf-8") as fh:
        table = {k.replace("⎵", " "): "x" for k in re.findall(r"^en: (.*)$", fh.read(), re.M)}
    names += len(re.findall(r"\.get\(\s*[\"']", src))
    if re.search(r"(\.get\(|[\w\])]\[)\s*_nbL\([^\[\]]*\)\s*[\]),]", i18n.apply(src, table)[0]):
        bad.append(os.path.relpath(path, ROOT))
row("N2", names > 0 and not bad, "%d names looked up, translated by mistake: %s" % (names, bad or 0))
print("I18N NAMES OK" if not fails else "I18N NAMES RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
