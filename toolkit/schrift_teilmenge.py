"""Runde 6 (29.11.2026, Werkstatt N; Sase: „vorsorglich Platz schaffen“, ML lag 2,4 KB unter 800 000 B) — DIE LESESCHRIFT NUR MIT
DEN ZEICHEN, DIE DIE NOTEBOOKS BRAUCHEN.

Newsreader (normal und kursiv) setzt nur festen Text: Lesefassungen, Titel, Hinweise des Lesers. Eingaben (Antwortfelder, Code,
Vorschlag) stehen in Instrument Sans bzw. JetBrains Mono — diese beiden bleiben vollständig. Die Teilmenge behält:
  * ASCII 0x20–0x7E, dazu
  * jedes Zeichen aus den Lesefassungen aller Notebooks (dist/inhalt/*/*/lesefassung.*.html, de und en) und aus den Texten des
    Lesers (reader/js/reader/00-selection.js … 17-page-end.js), soweit die Schrift es hat.
Alle Achsen (wght, opsz) und alle OpenType-Funktionen (liga, pnum, tnum, kern, mark, mkmk, rvrn) bleiben. Ein Zeichen, das die
Teilmenge nicht hat, zeigt der Browser in der nächsten Schrift des Stapels (Georgia) — tests/regress/schrift_luft.py prüft, dass
in keiner Lesefassung ein solches Zeichen vorkommt. Lizenz: SIL OFL 1.1 ohne „Reserved Font Name“ (OFL-newsreader.txt), eine
Teilmenge ist erlaubt.
Die vollen Dateien (fontsource, latin) liegen in toolkit/fonts/voll/ und werden nicht eingebettet; neue Zeichen im Inhalt: neu bauen,
dieses Skript laufen lassen, noch einmal bauen.
    python3 toolkit/schrift_teilmenge.py <dist> [--quelle <ordner mit den vollen woff2>]   → schreibt toolkit/fonts/newsreader-*.woff2
Gemessen (29.11.): normal 132 000 → 93 672 B, kursiv 146 872 → 105 560 B."""
import sys, os, glob, html, io
from fontTools import subset
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__))
DATEIEN = ("newsreader-latin-opsz-normal.woff2", "newsreader-latin-opsz-italic.woff2")

def zeichen(dist):
    t = ""
    for f in glob.glob(os.path.join(dist, "inhalt", "*", "*", "lesefassung.*.html")):
        t += html.unescape(open(f, encoding="utf-8").read())
    for js in sorted(os.listdir(os.path.join(HERE, "reader", "js", "reader"))):    # T7 package 2: was 20-reader.js + 23-auswahl.js
        if js.endswith(".js") and js != "18-margin.js":
            t += open(os.path.join(HERE, "reader", "js", "reader", js), encoding="utf-8").read()
    return set(t) | set(chr(c) for c in range(0x20, 0x7F))

def teilmenge(quelle, ziel, z):
    f = TTFont(quelle); have = set(f.getBestCmap())
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["*"]; o.name_IDs = ["*"]; o.name_languages = ["*"]
    o.notdef_outline = True; o.glyph_names = False; o.legacy_kern = True; o.hinting = True
    s = subset.Subsetter(o); s.populate(unicodes=sorted(ord(c) for c in z if ord(c) in have)); s.subset(f)
    b = io.BytesIO(); f.flavor = "woff2"; f.save(b)
    open(ziel, "wb").write(b.getvalue())
    return len(b.getvalue())

if __name__ == "__main__":
    A = sys.argv[1:]
    dist = A[0]; quelle = A[A.index("--quelle") + 1] if "--quelle" in A else os.path.join(HERE, "fonts", "voll")
    z = zeichen(dist)
    for fn in DATEIEN:
        q, ziel = os.path.join(quelle, fn), os.path.join(HERE, "fonts", fn)
        vor = os.path.getsize(q)
        print("%s: %d → %d B (%d Zeichen gesucht)" % (fn, vor, teilmenge(q, ziel, z), len(z)))
