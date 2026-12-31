"""Override chains and dead rules in the reader's stylesheet.

Purpose: the measure for the CSS step of the reader refactor (T7, package 1). The
reader's hull stylesheet is the cascade of toolkit/reader/css/reader-base.css,
reader-layouts.css and reader-fit.css (in this order, see chapter_template.py
_NBREAD_CSS). The check finds:

  dead      a declaration that a LATER rule with the same selector, in the same
            at-rule context, sets again with the same or a stronger importance:
            it can never apply, whatever the page (safe to delete)
  repeated  a selector that has more than one rule in the same context
  unknown   a selector with a class or id that no reader source mentions
            (toolkit/reader/js, toolkit/*.py): candidate, not proof

    python3 tests/reader/css_check.py [--files a.css,b.css] [--list dead|unknown] [--fix]

--fix deletes the dead declarations (and rules left empty) in place, keeping
every other character. Needs tinycss2 (developer tool, not part of the build).
"""
from __future__ import annotations

import glob
import os
import re
import sys

import tinycss2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CSS = os.path.join(ROOT, "toolkit", "reader", "css")
DEFAULT = ["reader-base.css", "reader-layouts.css", "reader-fit.css"]


def split_top(text: str) -> list[str]:
    """Split a selector list at the commas outside parentheses."""
    parts, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return parts + [cur]


def clean(part: str) -> str:
    part = re.sub(r"\s+", " ", part).strip()
    return re.sub(r"\s*([>+~])\s*", r"\1", part)


def unboost(part: str) -> tuple[str, int]:
    """The selector without repeated classes in a compound (.nbrw.nbrw.l-app -> .l-app.nbrw) and how many
    were removed: repeating a class raises the specificity only, the matched elements stay the same."""
    if re.search(r":(is|where|not|has)\(", part):
        return part, 0
    out, removed = [], 0
    for token in re.split(r"([ >+~])", part):
        if token in (" ", ">", "+", "~") or not token:
            out.append(token)
            continue
        m = re.match(r"^([a-zA-Z*][\w-]*)?((?:[.#][\w-]+|\[[^\]]*\])*)((?::{1,2}[\w-]+(?:\([^)]*\))?)*)$", token)
        if not m:
            out.append(token)
            continue
        simple = re.findall(r"[.#][\w-]+|\[[^\]]*\]", m.group(2))
        removed += len(simple) - len(set(simple))
        out.append((m.group(1) or "") + "".join(sorted(set(simple))) + m.group(3))
    return "".join(out), removed


def norm_selector(prelude: list) -> str:
    text = re.sub(r"/\*.*?\*/", "", tinycss2.serialize(prelude), flags=re.S)
    return ",".join(sorted(clean(p) for p in split_top(text)))


def declarations(content: list) -> list:
    return [d for d in tinycss2.parse_blocks_contents(content, skip_comments=True, skip_whitespace=True)
            if d.type == "declaration"]


class Rule:
    def __init__(self, file: str, context: str, selector: str, node, order: int) -> None:
        self.file, self.context, self.selector, self.node, self.order = file, context, selector, node, order
        self.decls = declarations(node.content)


def rules_of(path: str, order0: int) -> list[Rule]:
    text = open(path, encoding="utf-8").read()
    out: list[Rule] = []

    def walk(nodes: list, context: str) -> None:
        for n in nodes:
            if n.type == "qualified-rule":
                out.append(Rule(path, context, norm_selector(n.prelude), n, order0 + len(out)))
            elif n.type == "at-rule" and n.content is not None and n.at_keyword.lower() in ("media", "supports"):
                inner = tinycss2.parse_rule_list(n.content, skip_comments=True, skip_whitespace=True)
                walk(inner, context + "@" + n.at_keyword + " " + re.sub(r"\s+", " ", tinycss2.serialize(n.prelude)).strip())

    walk(tinycss2.parse_stylesheet(text, skip_comments=True, skip_whitespace=True), "")
    return out


def analyse(files: list[str]) -> tuple[list, dict, list]:
    """dead = declarations that lose, for EVERY part of their selector list, against a rule on the same
    elements (same selector up to repeated classes, same at-rule context) with a higher
    (importance, specificity bonus, order)."""
    rules: list[Rule] = []
    for f in files:
        rules += rules_of(f, len(rules))
    by_key: dict[tuple, list] = {}
    for r in rules:
        for part in r.selector.split(",") if ":is(" not in r.selector else [r.selector]:
            key, bonus = unboost(part)
            by_key.setdefault((r.context, key), []).append((r, bonus))
    dead = []
    for r in rules:
        parts = r.selector.split(",") if ":is(" not in r.selector else [r.selector]
        for d in r.decls:
            def beaten(part: str) -> bool:
                key, bonus = unboost(part)
                mine = (d.important, bonus, r.order)
                return any(r2 is not r and (d2.important, b2, r2.order) > mine
                           for r2, b2 in by_key[(r.context, key)] for d2 in r2.decls if d2.lower_name == d.lower_name)
            if all(beaten(p) for p in parts):
                dead.append((r, d))
    repeated = {k: v for k, v in by_key.items() if len(v) > 1}
    return rules, repeated, dead


def known_names() -> str:
    srcs = glob.glob(os.path.join(ROOT, "toolkit", "reader", "js", "**", "*"), recursive=True)
    srcs += glob.glob(os.path.join(ROOT, "toolkit", "*.py")) + glob.glob(os.path.join(ROOT, "toolkit", "chapters", "*.py"))
    srcs += glob.glob(os.path.join(ROOT, "notebooks", "*", "chapters", "*.py"))
    return "\n".join(open(p, encoding="utf-8", errors="replace").read() for p in srcs if os.path.isfile(p))


def unknown(rules: list[Rule]) -> list[tuple[Rule, str]]:
    corpus = known_names()
    out = []
    for r in rules:
        for name in sorted(set(re.findall(r"[.#](-?[_a-zA-Z][\w-]*)", r.selector))):
            if name not in corpus:
                out.append((r, name))
                break
    return out


def fix(dead: list) -> int:
    """Delete dead declarations by their source positions (line/column of tinycss2), file by file."""
    by_file: dict[str, list] = {}
    for r, d in dead:
        by_file.setdefault(r.file, []).append(d)
    n = 0
    for path, decls in by_file.items():
        text = open(path, encoding="utf-8").read()
        lines = text.split("\n")
        starts = [0]
        for ln in lines:
            starts.append(starts[-1] + len(ln) + 1)
        spans = []
        for d in decls:
            a = starts[d.source_line - 1] + d.source_column - 1
            b = text.find(";", a)
            close = text.find("}", a)
            if b == -1 or (close != -1 and close < b):
                b = close - 1          # last declaration without a semicolon
            spans.append((a, b + 1))
        for a, b in sorted(spans, reverse=True):
            text = text[:a] + text[b:]
            n += 1
        text = re.sub(r"(^|})([^{}@]*?)\{\s*\}", lambda m: m.group(1) if "/*" not in m.group(2) else m.group(0), text)
        open(path, "w", encoding="utf-8").write(text)
    return n


def main(argv: list[str]) -> int:
    def opt(flag: str, default: str | None = None) -> str | None:
        return argv[argv.index(flag) + 1] if flag in argv else default

    files = [os.path.join(CSS, f) for f in (opt("--files") or ",".join(DEFAULT)).split(",")]
    rules, repeated, dead = analyse(files)
    unk = unknown(rules)
    size = sum(os.path.getsize(f) for f in files)
    print(f"reader CSS: {len(files)} files, {size} bytes, {len(rules)} rules, "
          f"{sum(len(r.decls) for r in rules)} declarations")
    print(f"  repeated selectors: {len(repeated)} (rules: {sum(len(v) for v in repeated.values())})")
    print(f"  dead declarations (set again later by the same selector): {len(dead)}")
    print(f"  selectors with a name no reader source mentions: {len(unk)}")
    what = opt("--list")
    if what == "dead":
        for r, d in dead:
            print("   ", os.path.basename(r.file), r.context or "-", r.selector[:80], d.lower_name)
    if what == "unknown":
        for r, name in unk:
            print("   ", os.path.basename(r.file), name, "|", r.selector[:100])
    if "--fix" in argv:
        print(f"  deleted {fix(dead)} dead declarations")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
