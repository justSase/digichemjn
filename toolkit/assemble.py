r"""Ladeteil — puts toolkit/chapter_template.py back together at BUILD time.

2026-09-28 (S · Aufteilung, Hauptwerkstatt). The toolkit used to be one file of
~13 000 lines, so three workshops could not work on it at once. The CSS and the
page scripts now live in their own files:

    toolkit/reader/css/*.css          the reader's stylesheet (_NBREAD_CSS, the hull's leser.css)
    toolkit/reader/css/hull/          lesen.css, the page of lesen.html (paket.write_huelle)
    toolkit/reader/js/plans/*.js      live figures: the board (draws a figure in the browser) and one plan per figure
    toolkit/reader/js/reader/*.js     the reader (_nbread_js, the hull's reader.js): selection for suggestions,
                                      the reader window in 17 pieces, the margin column
    toolkit/reader/js/hull/           lader.js and lesen.html.in of dist/huelle/<toolkit>/ (paket.write_huelle)

T7 package 2 (24.12.2026, Werkstatt T): the scripts moved from toolkit/js/NN-*.js to toolkit/reader/js/ —
21-tafel → plans/01-board, 22-plaene → plans/02-plans, 23-auswahl → reader/00-selection, 20-reader →
reader/01-start … 17-page-end (cut at its section lines, verbatim), 24-rand → reader/18-margin,
10–19-rail-* → rail/01-host … 10-title-sync, 01-jump and 02-loading → lab/, huelle/ → hull/.
Then the Lab document's page chrome went (Sase 24.12.2026): css/01–14, rail/, lab/ and with them the minifier
(the reader is shipped as written); css/huelle/lesen.css → reader/css/hull/lesen.css.

chapter_template.py keeps a marker line where each file goes:
    /*@include reader/css/reader-base.css*/      //@include reader/js/reader/01-start.js
template() replaces every marker line by the file's text, verbatim, and returns
the ONE text that is embedded in the notebook — exactly what chapter_template.py
was before the split (proved: Complex v1.16 byte-identical, sha 015c3df5…).
The notebook stays ONE file that runs everywhere; nothing is read at run time.

RULES FOR THE PIECES (they are cut out of Python string literals, verbatim):
  * reader/css/*.css is the body of a plain string (not formatted, not minified).
  * the .js files are the body of a RAW string: verbatim, but never three double
    quotes in a row. __NBREADV__ / __NBREADID__ are filled in by _nbread_js or by lader.js.
  * The ORDER is the order of the markers (the cascade and the script depend on
    it). The numbers in the names only sort the folder. A piece is not a whole
    unit on its own: the reader pieces are one function body cut in 17.
  * A new file must get a marker line, a removed file must lose it — template()
    refuses a file without a marker, a marker without a file, and a piece that
    does not end in a newline.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
_MARK = re.compile(r"^(?:/\*@include ([\w./-]+)\*/|//@include ([\w./-]+))\n", re.M)


def _read(rel):
    with open(os.path.join(HERE, rel), encoding="utf-8") as f:
        return f.read()


# Folders whose every file must have a marker line (hull/ is read by paket.write_huelle, not by template()).
PIECE_DIRS = (("reader/css", ".css"), ("reader/js/plans", ".js"), ("reader/js/reader", ".js"))
READER_JS = re.compile(r"^//@include (reader/js/(?:plans|reader)/[\w.-]+\.js)\n", re.M)


def source_files():
    """Every CSS/JS piece, relative to toolkit/ (each must be named by exactly one marker line)."""
    return ["%s/%s" % (d, f) for d, ext in PIECE_DIRS for f in os.listdir(os.path.join(HERE, d)) if f.endswith(ext)]


def reader_js_files():
    """The pieces of the reader script in hull order (the markers of _nbread_js), relative to toolkit/."""
    return READER_JS.findall(_read("chapter_template.py"))


def reader_js_source():
    """The reader script as the pieces give it (before __NBREADV__/__NBREADID__ are filled in), for tests."""
    return "".join(_read(rel) for rel in reader_js_files())


def template():
    src = _read("chapter_template.py")
    used = []

    def put(m):
        rel = m.group(1) or m.group(2)
        text = _read(rel)
        if not text.endswith("\n"):
            raise SystemExit("assemble: %s does not end in a newline" % rel)
        used.append(rel)
        return text

    out = _MARK.sub(put, src)
    if re.search(r"^[ \t]*(?:/\*|//)[ \t]*@include", out, re.M):
        raise SystemExit("assemble: a marker line was not understood (indented? typo?)")
    have = sorted(source_files())
    if sorted(used) != have or len(used) != len(set(used)):
        raise SystemExit("assemble: markers %s do not match the files %s"
                         % (sorted(used), have))
    return out


if __name__ == "__main__":
    import hashlib, sys
    t = template()
    print("assembled %d bytes, sha256 %s" % (len(t.encode()), hashlib.sha256(t.encode()).hexdigest()[:16]))
