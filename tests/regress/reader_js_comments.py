"""The comments of the reader JS are English (track T, package 4, 26.12.2026).

Code, files and comments are English (Umbau-Plan 24.12.); the reader's visible words, CSS classes, data- names and
stored keys stay German (interfaces and tests). A comment may quote a German word of the page in „…“ or "…".

    python3 tests/regress/reader_js_comments.py
  C1  the comments are found (same count as a JS parser: 378 at package 4; a broken scan shows here)
  C2  no comment has German outside quotes: no umlaut or ß, no German function word (red on 9b10ac5)
  C3  no comment names a file of the reader from before T7 (20-reader.js, 21-tafel.js, 22-plaene.js, 23-auswahl.js,
      24-rand.js, 19-leser3o.css): they are toolkit/reader/js/… and toolkit/reader/css/… now
exit 0 = READER JS COMMENTS OK."""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
JS = os.path.join(ROOT, "toolkit", "reader", "js")
GERMAN = re.compile(r"[äöüßÄÖÜ]|\b(der|die|das|und|nicht|ist|wird|werden|bei|mit|für|ein|eine|einen|auf|nur|noch|wenn|statt|"
                    r"oder|sonst|jetzt|bleibt|wie|zum|zur|dem|den|des|aus|nach|alle|kein|keine|schon|steht|sind|hat|auch|dass|"
                    r"vorher|bisher|immer|hier|dort|Seite|Leser|Knopf|Abbildung|Kapitel)\b")
OLD_FILES = re.compile(r"\b(20-reader\.js|21-tafel\.js|22-plaene\.js|23-auswahl\.js|24-rand\.js|19-leser3o\.css)")
fails = []


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", detail))
    if not ok:
        fails.append(name)


def comments(src):
    """Comments of a JS source: strings, template literals and regular expressions are skipped."""
    out, i, n, prev = [], 0, len(src), ""
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(src[i:j])
            i = j
        elif src.startswith("/*", i):
            j = src.index("*/", i + 2) + 2
            out.append(src[i:j])
            i = j
        elif c in "'\"`":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                elif c == "`" and src.startswith("${", j):
                    depth, j = 1, j + 2
                    while depth:
                        depth += (src[j] == "{") - (src[j] == "}")
                        j += 1
                    continue
                j += 1
            i, prev = j + 1, c
        elif c == "/" and (prev == "" or prev in "(,=:[!&|?{};+-*%<>~^" or re.search(r"\b(return|typeof|case)\s*$", src[max(0, i - 8):i])):
            j, cls = i + 1, False
            while src[j] != "/" or cls:
                if src[j] == "\\":
                    j += 1
                elif src[j] == "[":
                    cls = True
                elif src[j] == "]":
                    cls = False
                j += 1
            i, prev = j + 1, "/"
        else:
            if not c.isspace():
                prev = c
            i += 1
    return out


def unquoted(text):
    """The comment without quoted page words and without workshop names (Werkstatt R4-Leser)."""
    text = re.sub(r"Werkstatt [\w-]+", "", text)
    return re.sub(r"„[^“]*“|\"[^\"\n]*\"|'[^'\n]*'", "", re.sub(r"„[^“]*$|^[^„“]*“", "", text, flags=re.M))


found = []
for path in sorted(glob.glob(os.path.join(JS, "*", "*.js"))):
    for c in comments(open(path, encoding="utf-8").read()):
        found.append((os.path.relpath(path, JS), c))
row("C1", len(found) >= 300, "%d comments in %d files" % (len(found), len({f for f, _ in found})))
german = [(f, c) for f, c in found if GERMAN.search(unquoted(c))]
row("C2", not german, "%d comments with German%s" % (len(german), (": " + " | ".join(
    "%s %s" % (f, c[:60].replace("\n", " ")) for f, c in german[:4])) if german else ""))
old = [(f, OLD_FILES.search(c).group(0)) for f, c in found if OLD_FILES.search(c)]
row("C3", not old, "%d comments name an old reader file%s" % (len(old), (": " + ", ".join("%s %s" % o for o in old[:6])) if old else ""))
print("READER JS COMMENTS OK" if not fails else "READER JS COMMENTS RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
