"""Write the measured amplifier counts (toolkit/tools/css_unboost.py) into the reader CSS sources.

Developer tool, track T package 3 (26.12.2026). For every qualified rule of reader-base.css, reader-layouts.css and
reader-fit.css the key "<media context> <selector>" is looked up in the result of css_unboost.py; where the rule needs
fewer repeats than it has (1 <= need < n), the repeats in its selector are cut to need. Only the selector text changes,
every other character stays. The keys are normalised like the browser's CSSStyleRule.selectorText. Rules the probe
did not see (need 0: no tested page matched) stay as they are. Prove the result with tests/reader/style_snapshot.py
and the picture snapshot (tests/reader/reader_snapshot.py).

    python3 toolkit/tools/apply_unboost.py need.json [toolkit/reader/css] [--dry]

Needs tinycss2.
"""
from __future__ import annotations

import json
import os
import re
import sys

import tinycss2

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ("reader-base.css", "reader-layouts.css", "reader-fit.css")
AMP = re.compile(r"(\.[\w-]+)(?:\1(?![\w-]))+")   # the repeat must end there: .l-rand.l-rand-eigen is no amplifier


def norm_sel(s: str) -> str:
    """A selector as the browser writes it back (no comments, quoted attribute values, spaced combinators)."""
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\[([\w-]+)([~|^$*]?=)'([^']*)'\]", r'[\1\2"\3"]', s)
    s = re.sub(r'\[([\w-]+)([~|^$*]?=)([^"\]\s]+)\]', r'[\1\2"\3"]', s)
    s = re.sub(r"\s*,\s*", ", ", s)
    s = re.sub(r"\s*([>~])\s*", r" \1 ", s)
    s = re.sub(r"(?<![\d(n])\s*\+\s*(?![\d])", " + ", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_media(m: str) -> str:
    m = re.sub(r"\s+", " ", m).strip()
    m = re.sub(r"\(\s*([\w-]+)\s*:\s*", r"(\1: ", m)
    return re.sub(r"\s*\)", ")", m)


def reduce(sel: str, k: int) -> str:
    return AMP.sub(lambda m: m.group(1) * min(k, len(m.group(0)) // len(m.group(1))), sel)


def apply_file(path: str, need: dict, seen: set, dry: bool) -> list:
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    starts = [0]
    for line in text.split("\n"):
        starts.append(starts[-1] + len(line) + 1)
    edits = []

    def walk(rules: list, ctx: str) -> None:
        for r in rules:
            if r.type == "qualified-rule":
                pre = tinycss2.serialize(r.prelude)
                off = starts[r.source_line - 1] + r.source_column - 1
                if text[off:off + len(pre)] != pre:
                    raise SystemExit(f"position mismatch {os.path.basename(path)}:{r.source_line}")
                key = ctx + " " + norm_sel(pre)
                v = need.get(key)
                if v:
                    seen.add(key)
                    if 1 <= v["need"] < v["n"]:
                        edits.append((off, len(pre), reduce(pre, v["need"]), r.source_line, v))
            elif r.type == "at-rule" and r.content is not None and r.at_keyword in ("media", "supports"):
                sub = tinycss2.parse_rule_list(r.content, skip_comments=True, skip_whitespace=True)
                walk(sub, ctx + "@" + norm_media(tinycss2.serialize(r.prelude)))

    walk(tinycss2.parse_stylesheet(text, skip_comments=True, skip_whitespace=True), "")
    done = []
    for off, n, new, line, v in sorted(edits, reverse=True):
        text = text[:off] + new + text[off + n:]
        done.append((os.path.basename(path), line, v["n"], v["need"]))
    if not dry:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return done


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    with open(args[0], encoding="utf-8") as fh:
        need = json.load(fh)["rules"]
    css = args[1] if len(args) > 1 else os.path.join(os.path.dirname(HERE), "reader", "css")
    seen: set = set()
    done = [d for fn in FILES for d in apply_file(os.path.join(css, fn), need, seen, "--dry" in argv)]
    print("applied", len(done), "reductions" + (" (dry)" if "--dry" in argv else ""))
    for fn, line, n, k in done:
        print(f"  {fn}:{line} {n} -> {k}")
    missing = [k for k in need if k not in seen]
    print("probe keys not found in the sources:", len(missing))
    for k in missing[:20]:
        print("  ", k[:160])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
