"""Reader CSS without amplifier selectors where the snapshots can prove it (track T, package 4, 26.12.2026).

An amplifier repeats a class in one compound (.nbrw.nbrw.l-app): it matches the same elements and only raises the
specificity. Package 3 brought them from 93 down to 20 (17 rules in the sources plus 3 false hits of the old pattern,
which also matched .l-rand.l-rand-eigen). Package 4 dissolves the 11 that overrode another rule (same specificity,
the winner later in the file). What may stay are the 6 rules on pages the reader snapshot does not open (app header,
phone panel and sheet, margin pen); this list is the allowed set.

    python3 tests/regress/reader_css_amplifiers.py
  A1  every amplified rule in toolkit/reader/css/*.css is in ALLOWED (red before package 4: 17 rules, 11 not allowed)
  A2  the pattern does not take a class for a prefix of another (.l-rand.l-rand-eigen is no amplifier)
exit 0 = READER CSS AMPLIFIERS OK."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
AMP = re.compile(r"(\.[\w-]+)(?:\1(?![\w-]))+")
ALLOWED = {
    ".nbrw.nbrw.l-app .l-rand .l-notiz-g",
    ".nbrw.nbrw.l-app.l-appkopf",
    ".nbrw.nbrw.l-app.l-appkopf .l-kopf",
    ".nbrw.nbrw.l-app.l-appkopf .l-blatt",
    ".nbrw.nbrw.nbrw.l-app[data-l-inhalt-auf] .l-inhalt",
    ".nbrw.nbrw.l-app .l-blatt",
}
fails = []


def split_top(sel):
    """The selector list split at the commas outside parentheses."""
    parts, depth, cur = [], 0, ""
    for ch in sel:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and not depth:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return parts + [cur]


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", detail))
    if not ok:
        fails.append(name)


found = []
for path in sorted(glob.glob(os.path.join(ROOT, "toolkit", "reader", "css", "**", "*.css"), recursive=True)):
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), open(path, encoding="utf-8").read(), flags=re.S)
    for no, line in enumerate(text.split("\n"), 1):
        for sel in re.findall(r"([^{}@;]+)\{", line):
            for part in split_top(sel):
                part = part.strip()
                if AMP.search(part):
                    found.append((os.path.basename(path), no, part))
bad = [f for f in found if f[2] not in ALLOWED]
detail = "; ".join("%s:%d %s" % b for b in bad[:6])
row("A1", not bad, "%d amplified selectors, %d not allowed%s" % (len(found), len(bad), (": " + detail) if bad else ""))
row("A2", not AMP.search(".nbrw.l-app .l-rand.l-rand-eigen") and AMP.search(".nbrw.nbrw.l-app"), "pattern exact")
print("READER CSS AMPLIFIERS OK" if not fails else "READER CSS AMPLIFIERS RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
