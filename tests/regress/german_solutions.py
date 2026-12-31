"""German programs differ from the English ones in their comments only (track T, 28.12.2026).

    python3 tests/regress/german_solutions.py [--dist dist]
  P1  the German solution of every coding exercise has no English comment (a comment that is the same in both languages may
      hold formulas and names of the program, no words)
  P2  without comments, German and English are the same character by character: solutions and code templates
  P3  every solution is accepted: the German one by the German check, the English one by the English check;
      each runs once
red on f791eae: P1 in nine exercises (Complex 1, 4, 5, 6; Sets 1, 3, 5, 6, 7). exit 0 = OK."""
import contextlib
import glob
import html
import io
import json
import os
import re
import sys
import tokenize

A = sys.argv[1:]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIST = os.path.abspath(A[A.index("--dist") + 1]) if "--dist" in A else os.path.join(ROOT, "dist")
ENGLISH = {"the", "of", "is", "are", "and", "or", "not", "this", "that", "with", "from", "for", "first", "then", "real", "number", "numbers",
           "right", "left", "set", "to", "has", "each", "per", "two", "which", "cannot", "return", "upper", "limit", "count", "counted"}


def parts(src):
    """(the program without its comments, the comments)"""
    lines, notes = src.split("\n"), []
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type == tokenize.COMMENT:
            notes.append(t.string.lstrip("# ").strip())
            lines[t.start[0] - 1] = lines[t.start[0] - 1][:t.start[1]].rstrip()
    return "\n".join(lines), notes


def english(note, code, same):
    words = re.findall(r"[^\W\d_]{2,}", re.sub(r"\b\w+\(", "(", note))      # a call such as range(…) is no word
    names = set(re.findall(r"\w+", code)) | {"sqrt", "conj", "pi"}
    words = [x for x in words if x not in names]
    return bool({x.lower() for x in words} & ENGLISH) or (same and any(len(x) > 2 for x in words))


def templates(path):
    with open(path, encoding="utf-8") as fh:
        s = fh.read()
    return {m[1]: html.unescape(re.sub("<[^>]+>", "", m[2]))
            for m in re.finditer(r"class=['\"][^'\"]*nbrw-copy[^>]*data-task=['\"](\w+)['\"].*?<code[^>]*>(.*?)</code>", s, re.S)}


bad, n, stubs = {"P1": [], "P2": [], "P3": []}, 0, 0
for f in sorted(glob.glob(os.path.join(DIST, "inhalt", "*", "*", "daten.json"))):
    nb = f.split(os.sep)[-3]
    with open(f, encoding="utf-8") as fh:
        data = json.load(fh)
    for c in data["code"]:
        where, sol = "%s %s" % (nb, c["task"]), c["loesung"]["code"]
        n += 1
        code, notes = parts(sol["de"])
        code_en, notes_en = parts(sol["en"])
        bad["P1"] += ["%s: %s" % (where, x) for x in notes if english(x, code, x in notes_en)]
        if code != code_en or len(notes) != len(notes_en):
            bad["P2"].append(where + ": solution")
        for lang in ("de", "en"):
            ns = {"__name__": "x"}      # one room for program and check, as in the reader (09-coding.js)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    exec("import numpy as np\n" + sol[lang], ns)
                    exec(c["pruef"][lang], ns)
                    ok, say = ns["_nbrw_check"](ns)
            except Exception as x:
                ok, say = False, repr(x)
            if not ok:
                bad["P3"].append("%s %s: %s" % (where, lang, str(say)[:90]))
    de, en = (templates(os.path.join(os.path.dirname(f), "lesefassung.%s.html" % x)) for x in ("de", "en"))
    if set(de) != set(en) or len(de) != len(data["code"]):
        bad["P2"].append("%s: templates %d de, %d en, %d exercises" % (nb, len(de), len(en), len(data["code"])))
    for k in set(de) & set(en):
        stubs += 1
        if parts(de[k])[0] != parts(en[k])[0]:
            bad["P2"].append("%s %s: template" % (nb, k))
for k, v in bad.items():
    print("%-4s %s  %s" % (k, "RED " if v or not n else "ok  ", v or "%d solutions%s" % (n, ", %d templates" % stubs if k == "P2" else "")))
print("GERMAN SOLUTIONS " + ("RED" if any(bad.values()) or not n else "OK"))
sys.exit(1 if any(bad.values()) or not n else 0)
