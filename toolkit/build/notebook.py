"""Build one notebook (.ipynb + reader packages in dist/) from notebooks/<id>/.

Purpose: the ONE builder for every notebook. It replaces the six copies
build_vorlage.py, build_complex.py, build_modeling.py, build_sets.py,
build_start.py and build_main.py, which differed only in the values that now
stand in notebooks/<id>/notebook.toml (title card, file name, chapter lists).
Chapter parts that are the same in several notebooks live once in
toolkit/chapters/; a notebook's own file of the same name wins.

Called by: build_all.sh, the PC build, tests that rebuild a notebook.
    python3 toolkit/build/notebook.py <id> [<id> …]     one or more notebooks
    python3 toolkit/build/notebook.py all               every folder in notebooks/
Each notebook builds in its own process (the toolkit keeps module state).
Environment: DIGICHEM_DIST=0 skips dist/; DIGICHEM_LAB=1 keeps the Lab cargo.

Reads: notebooks/<id>/notebook.toml, notebooks/<id>/chapters/*, toolkit/chapters/*,
toolkit/*.py, toolkit/reader, toolkit/de.txt.
Writes: notebooks/<id>/<file>_v<NB_VERSION>.ipynb, dist/huelle/<toolkit>/,
dist/inhalt/<id>/<NB_VERSION>/, dist/kurse.json.
Tests: tests/notebooks/build_snapshot.py (every output byte-equal with the
recorded build), tests/run_regress.py, tests/reader/reader_snapshot.py.

The build steps (the reasons are in the project's change log, git history of the
old build_*.py scripts):
  1. the mega-cell: installer, toolkit, profiles, setup, the three
     chapter groups (Introduction, Content, Appendix), notebook end, panel, cover
  2. formulas that do not depend on the seed are typeset by the build (math_pre)
  3. the cover facts (goals, chapters, time) come from running the cell (card_facts);
     a second run in German gives the German cover
  4. comments go (slim), CSS/JS travel packed (packz), the cell becomes the short
     cell with one line of cargo (shortcell)
  5. the .ipynb opens on a still preview; metadata carries id, title, version, licence
  6. dist/: hull and content package (paket.ausgaenge), then the download cell shows
     the package instead of the cargo (paketzelle.einbauen)
"""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT = os.path.dirname(BUILD_DIR)
ROOT = os.path.dirname(TOOLKIT)
NOTEBOOKS = os.path.join(ROOT, "notebooks")
SHARED_CHAPTERS = os.path.join(TOOLKIT, "chapters")
DIST = os.path.join(ROOT, "dist")

# German run line of the start cell, by form of address (the template addresses
# its readers formally, the subject notebooks informally)
RUN_LINE_DE = {"Sie": "Führen Sie die Zelle darunter aus", "du": "Führe die Zelle darunter aus"}
LOCKED = {"editable": False, "deletable": False}
COVER_MARK = 'display(IHTML("<!--NBCOVER-->"))'
GROUP_ENDS = (
    'group_end("Introduction", icon="👋", top_color="#8894a0", open_=False, anchor="grp_intro")',
    'group_end("Content", icon="📚", top_color="#2c6e91", anchor="grp_content")',
    'group_end("Appendix", icon="📑", top_color="#8894a0", open_=False, anchor="grp_appendix")',
)
# the cover's own words in German (replaced in the German cover, pair by pair)
COVER_PAIRS_DE = [
    ('title="run the whole notebook"', 'title="das ganze Notebook ausf\u00fchren"'),
    ('>Play</div>', '>Start</div>'),
    ('runs every cell &mdash; or the menu', 'f\u00fchrt alle Zellen aus &mdash; oder im Men\u00fc'),
]
SERIES_PAIRS_DE = [
    ('>The series &middot; ', '>Die Reihe &middot; '),
    ('(this notebook)', '(dieses Notebook)'),
    ('Principles of Biophysics &amp; Computational methods</div>',
     'Grundlagen der Biophysik &amp; computergest\u00fctzte Methoden</div>'),
    ('>Sets</li>', '>Mengen</li>'),
    ('>Introduction to digi Notebooks</li>', '>Einführung in digi Notebooks</li>'),
    ('>Complex Numbers <span', '>Komplexe Zahlen <span'),
    ('<b>Not running yet</b> &mdash; this is a saved preview, its buttons do nothing. '
     'Run the cell below (or <i>Run &#9656; Run All Cells</i>).<br>', ''),
]


@dataclass
class Notebook:
    """notebooks/<id>/notebook.toml (the values) and the folder it lies in."""

    id: str
    folder: str
    file: str
    title: str
    series: str
    lead: str
    address: str
    content: list[str]
    # Introduction: how to use it, what it teaches, the road map (no Setup chapter since E21.13)
    foundational: list[str] = field(default_factory=lambda: ["controls.py", "howto.py", "teaches.py", "roadmap.py"])
    # Appendix: Conclusion (summary + glossary), then the references, filled by a finalizer once every
    # chapter has run; multiple choice and own data are out for now (E25.l), their sources stay
    appendix: list[str] = field(default_factory=lambda: ["conclusion.py", "refs.py"])
    progress: str = "progress.py"           # the panel, last: by then every chapter is registered
    setup: str = "_setup.py"

    @classmethod
    def load(cls, folder: str) -> Notebook:
        """Read notebook.toml of a notebook folder."""
        with open(os.path.join(folder, "notebook.toml"), "rb") as fh:
            cfg = tomllib.load(fh)
        if cfg["address"] not in RUN_LINE_DE:
            raise SystemExit(f"{folder}: address must be one of {', '.join(RUN_LINE_DE)}")
        return cls(folder=folder, **cfg)

    def chapter_path(self, name: str) -> str:
        """The notebook's own chapter file, else the shared one in toolkit/chapters/."""
        own = os.path.join(self.folder, "chapters", name)
        if os.path.exists(own):
            return own
        shared = os.path.join(SHARED_CHAPTERS, name)
        if os.path.exists(shared):
            return shared
        raise SystemExit(f"{self.id}: chapter {name} neither in chapters/ nor in toolkit/chapters/")


def read(path: str) -> str:
    """A text file (UTF-8)."""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def found(pattern: str, text: str) -> str:
    """Group 1 of the first match; the build stops if there is none."""
    m = re.search(pattern, text)
    if m is None:
        raise SystemExit(f"build: {pattern!r} not found")
    return m.group(1)


def code_cell(src: str, hide: bool = True) -> dict:
    """A locked code cell. Hidden code: jupyter.source_hidden (Lab, Notebook 7, Lite,
    VS Code) and Colab's form view (#@title first line); the output is never collapsed."""
    meta: dict[str, object] = dict(LOCKED)
    if hide:
        meta.update({"jupyter": {"source_hidden": True, "outputs_hidden": False},
                     "collapsed": False, "cellView": "form"})
        if not src.startswith("#@title"):
            src = "#@title " + src[1:].lstrip() if src.startswith("#") else src
    return {"cell_type": "code", "execution_count": None, "metadata": meta,
            "outputs": [], "source": src.splitlines(keepends=True)}


def markdown_cell(src: str) -> dict:
    """A locked markdown cell."""
    return {"cell_type": "markdown", "metadata": dict(LOCKED), "source": src.splitlines(keepends=True)}


def title_html(nb: Notebook) -> str:
    """Title card + cover. Inline styles only: until the cell has run nothing else
    styles it, and JupyterLab's sanitiser keeps classes but strips handlers, so the
    Play button carries a class the page script listens for. <!--NBFACTS--> and
    <!--NBTIMELINE--> are filled from the notebook itself (card_facts)."""
    return (
        '<div class="nbtitle" style="text-align:center;margin:26px 0 8px">'
        '<div class="nbtitle-card" style="display:inline-block;background:#f8fafb;'
        'border:1px solid #dde5ec;border-radius:16px;padding:32px 56px;'
        'max-width:94%;box-sizing:border-box">'
        '<div class="nbtitle-h" style="font-size:2.05em;font-weight:800;color:#33475b;'
        'line-height:1.15;letter-spacing:.2px">' + nb.title + '</div>'
        '<div class="nbtitle-rule" style="width:62px;height:2px;border-radius:2px;'
        'background:#cbd5de;margin:13px auto 11px"></div>'
        '<div class="nbtitle-sub" style="color:#7a8794;font-size:.78em;font-weight:700;'
        'letter-spacing:2.4px;text-transform:uppercase;line-height:1.5">'
        + nb.series + '</div>'
        '</div>'
        '<div class="nbtitle-lead" style="color:#5b6b7b;max-width:720px;margin:18px auto 0;'
        'font-style:italic;font-size:1.06em">' + nb.lead + '</div>'
        '<!--NBFACTS-->'
        '<div class="nbcover nbid-' + nb.id + '" style="max-width:940px;margin:26px auto 0">'
        '<button class="nbbtn nbrunall nbcover-play" title="run the whole notebook" '
        'style="display:block;margin:0 auto;width:74px;height:74px;border-radius:50%;border:2px solid #8b98a5;'
        'background:transparent;color:#8b98a5;cursor:pointer;font-size:26px;line-height:1;padding:0 0 0 6px">'
        '&#9654;</button>'
        '<div class="nbcover-play-lab" style="margin-top:10px;font-size:.82em;font-weight:800;'
        'letter-spacing:2.4px;text-transform:uppercase;color:#8b98a5">Play</div>'
        '<div class="nbcover-hint" style="color:#8b98a5;font-size:.86em;margin-top:9px">'
        'runs every cell &mdash; or the menu <i>Run &#9656; Run All Cells</i></div>'
        '<div class="nbcover-map" style="margin:26px auto 0;text-align:center"><!--NBTIMELINE-->'
        '</div>'
        '</div>'
        '</div>')


def start_line(nb: Notebook) -> str:
    """The markdown cell: ONE paragraph of plain Markdown (every front end puts it over
    the cell), en + de, a hint per program and the warning not to edit the cell.
    No HTML entities: outlines (VS Code) show the characters as they are; the gaps
    are en spaces (U+2002)."""
    return (
        '<span class="nbtitle nbstart">▶\u2002**Run the cell below** (or *Run ▸ Run All Cells*)'
        '\u2002·\u2002▶\u2002**' + RUN_LINE_DE[nb.address] + '** (oder *Run ▸ Run All Cells*)</span><br>'
        '<span class="nbstart-env">PyCharm: *Open in Project* · VS Code: *Trust* + '
        'extension/Erweiterung *Jupyter*</span><br>'
        '<span class="nbstart-warn">⚠\u2002**Do not edit the cell below** — any change breaks the notebook. '
        'Reading its code is fine: to build your own notebooks (→ Vorlage) — and yes, you could hack into the '
        'solutions that way (cheating yourself).</span><br>'
        '<span class="nbstart-warn">⚠\u2002**Die Zelle darunter nicht ändern** — eine Änderung macht das '
        'Notebook unbenutzbar. Der Code darf gelesen werden: zum Bauen eigener Notebooks/Inhalte (→ Vorlage) — '
        'und ja, man könnte sich damit auch in die Lösungen hacken (Selbstbetrug).</span>')


def cover_out_of(title: str) -> str:
    """The cover as the cell's output: neutral colours, tidied order, named nbcover-out."""
    from card_facts import cover_neutral, cover_order
    return cover_neutral(cover_order(title)).replace('<div class="nbtitle"', '<div class="nbtitle nbcover-out"', 1)


class Builder:
    """The build of one notebook; run() in the notebook's folder (card_facts reads chapters/ from there)."""

    def __init__(self, nb: Notebook) -> None:
        import i18n
        from assemble import template
        self.nb = nb
        self.i18n = i18n
        self.template = template()
        self.version = found(r'TOOLKIT_VERSION = "([^"]+)"', self.template)
        self.nb_version = found(r'NB_VERSION = "([^"]+)"', self.template)
        self.de_toolkit = i18n.load(os.path.join(TOOLKIT, "de.txt"))
        self.de_notebook = i18n.load(os.path.join(nb.folder, "chapters", "de.txt"))
        self.used: set[str] = set()
        self.title = title_html(nb)
        self.title_card_de = ""
        self.rw_cover: dict = {}
        self.rw_titles: dict = {}
        self.n_pre = self.n_rt = 0

    def tr(self, src: str, *tables: dict, where: str = "?") -> str:
        """Every reader-facing literal with an entry in a de.txt becomes _nbL(en, de)."""
        out, used = self.i18n.translate(src, *tables, where=where)
        self.used.update(used)
        return out

    def chapter_source(self, name: str) -> str:
        """A chapter file, translated, behind its section marker (kept by slim)."""
        text = self.tr(read(self.nb.chapter_path(name)), self.de_toolkit, self.de_notebook, where=name)
        return f"# ---- {name} ----\n{text}"

    def install_parts(self) -> tuple[str, str]:
        """Installer head (what the collapsed cell reads) and the installer's rest.
        (The Lab loading view _NBLOADJS between them went with the Lab document, 24.12.2026.)"""
        head_1, head_2, rest = read(os.path.join(TOOLKIT, "install_cell.py")).split("\n", 2)
        return head_1 + "\n" + head_2, rest

    def mega_cell(self, title_card: str) -> str:
        """Everything the notebook runs, as one text (step 1)."""
        head, rest = self.install_parts()
        tpl = self.tr(self.template, self.de_toolkit, where="toolkit")
        if "def _nbL(" not in tpl:
            tpl = self.i18n.FALLBACK + tpl
        profiles = self.tr(read(os.path.join(TOOLKIT, "profiles.py")), self.de_toolkit, where="profiles")
        setup = self.tr(read(os.path.join(self.nb.folder, "chapters", self.nb.setup)),
                        self.de_toolkit, self.de_notebook, where=self.nb.setup)
        parts = [head, rest, f"_NB_ID_EARLY = {self.nb.id!r}", tpl, "#@NBMATHPRE", profiles, setup,
                 f"title_card({title_card!r})",
                 "\n# ===== sections (all rendered from this one collapsed cell) ====="]
        for files, end in zip((self.nb.foundational, self.nb.content, self.nb.appendix), GROUP_ENDS, strict=True):
            parts.append("group_start()")
            parts.extend(self.chapter_source(f) for f in files)
            parts.append(self.tr(end, self.de_toolkit, where="build"))
        parts += ["notebook_end()", self.chapter_source(self.nb.progress), COVER_MARK]
        return "\n\n".join(parts)

    def german_cover_pairs(self, title_card: str, cover_out: str) -> list[tuple[str, str]]:
        """The cover's own words in German, replaced pair by pair (longest first)."""
        from card_facts import COVER_WORDS, series_of
        own = sorted((k for k in self.de_notebook if len(k) > 8 and k in title_card), key=len, reverse=True)
        pairs = [(k, self.de_notebook[k]) for k in own] + COVER_PAIRS_DE
        pairs += [(f">{a}</summary>", f">{b}</summary>") for a, b in COVER_WORDS[:2]]
        pairs += SERIES_PAIRS_DE
        series = series_of(self.nb.id)[1]
        if series:
            pairs.insert(0, (f">The series &middot; {html.escape(series['name'][0])}<",
                             f">Die Reihe &middot; {html.escape(series['name'][1])}<"))
        return [(a, b) for a, b in pairs if a in cover_out]

    def german_timeline(self, facts: dict, facts_de: dict) -> str:
        """The German run's timeline with the German card in every row's tooltip."""
        from card_facts import card_desc, desc_key
        tl_de, cards_de, out, last = facts_de["timeline_html"], card_desc("", "chapters/cards.de.txt"), [], 0
        rows_en = [tuple(r) + ("",) * (3 - len(r)) for r in facts["timeline"]]
        hits = list(re.finditer(r"(<div class='nbtl-row [^']*' title=')([^']*)(')", tl_de))
        assert len(hits) == len(rows_en), (len(hits), len(rows_en))
        for m, row in zip(hits, rows_en, strict=True):
            key = desc_key(*row)
            card = cards_de.get(key, "") if key else ""
            out += [tl_de[last:m.start(2)], m.group(2).split("&#10;")[0]
                    + (("&#10;" + html.escape(card, quote=True)) if card else "")]
            last = m.end(2)
        tl_de = "".join(out) + tl_de[last:]
        tl_de = re.sub(r"(<span class='nbtl-nm'[^>]*>)Kapitel (\d+): ", r"\1<b>\2</b>&ensp;", tl_de)
        return re.sub(r">Timeline &middot; (\d+) chapters &middot; (\d+) exercises &middot; (\d+) coding<",
                      r">Zeitleiste &middot; \1 Kapitel &middot; \2 Aufgaben &middot; \3 Code<", tl_de)

    def facts(self, mega: str) -> tuple[str, dict, str, dict]:
        """Run the cell headless in English and in German: (facts HTML, facts) for each."""
        from card_facts import card_desc, desc_key, facts_html
        facts_html_en, facts_en = facts_html(mega)
        os.environ["DIGICHEM_LANG"] = "de"
        try:
            facts_html_de, facts_de = facts_html(mega, quiet=True)
        finally:
            del os.environ["DIGICHEM_LANG"]
        tl = facts_en["timeline_html"]
        summary = (f"Zeitleiste &middot; {tl.count('nbtl-row nbtl-chapter')} Kapitel &middot; "
                   f"{tl.count(' nbtl-calc')} Aufgaben &middot; {tl.count(' nbtl-code')} Code")
        self.i18n.cover_map(facts_en["timeline"], facts_de["timeline"], desc_key,
                            card_desc("", "chapters/cards.de.txt"), facts_html_de,
                            {"tl": summary, "play": "Start",
                             "hint": "führt alle Zellen aus &mdash; oder im Menü <i>Run &#9656; Run All Cells</i>"})
        return facts_html_en, facts_en, facts_html_de, facts_de

    def covers(self, mega: str, title_card: str) -> tuple[str, dict]:
        """Typeset formulas, fill both cards from the notebook, build the two-language cover (steps 2, 3)."""
        from card_facts import COVER_LANG_CSS, COVER_LANG_RT, cover_parts, cover_two
        from math_pre import math_pre_code
        math, self.n_pre, self.n_rt = math_pre_code(mega)
        assert mega.count("#@NBMATHPRE") == 1
        mega = mega.replace("#@NBMATHPRE", math)
        old_call = f"title_card({title_card!r})"
        assert mega.count(old_call) == 1
        facts_html_en, facts_en, facts_html_de, facts_de = self.facts(mega)
        template_title = self.title
        self.title = self.title.replace("<!--NBFACTS-->", facts_html_en)
        assert self.title.count("<!--NBTIMELINE-->") == 1
        self.title = self.title.replace("<!--NBTIMELINE-->", facts_en["timeline_html"])
        title_card = title_card.replace("<!--NBFACTS-->", "")      # after Play only the subtitle (E8.17)
        self.title_card_de = self.i18n.title_de(title_card, self.de_notebook)
        self.used.update(k for k in self.de_notebook if len(k) > 8 and k in title_card)
        mega = mega.replace(old_call, f"title_card(_nbL({title_card!r}, {self.title_card_de!r}))")
        self.report_german()
        cover_en = cover_out_of(self.title)
        assert mega.count(COVER_MARK) == 1 and "<!--NB" not in cover_en
        pairs = self.german_cover_pairs(title_card, cover_en)
        cover_de = cover_out_of(template_title.replace("<!--NBFACTS-->", facts_html_de)
                                .replace("<!--NBTIMELINE-->", self.german_timeline(facts_en, facts_de)))
        for a, b in pairs:
            cover_de = cover_de.replace(a, b)
        assert "<!--NB" not in cover_de and "nbtitle-h" in cover_de
        self.rw_cover = {"en": cover_parts(cover_en), "de": cover_parts(cover_de)}
        assert all(self.rw_cover[lang]["card"] and self.rw_cover[lang]["tl"] for lang in ("en", "de")), self.rw_cover
        self.rw_titles = {lang: [r[1].split(": ", 1)[-1] for r in f["timeline"] if r[0] == "chapter"]
                          for lang, f in (("en", facts_en), ("de", facts_de))}
        assert len(self.rw_titles["en"]) == len(self.rw_titles["de"]) > 0, self.rw_titles
        assert len(pairs) >= 4, pairs
        two = cover_two(cover_en, cover_de)
        i0 = two.index(">", two.index('<div class="nbtitle nbcover-out"')) + 1
        two = two[:i0] + COVER_LANG_CSS + two[i0:]
        cover_code = (f"_nbcv = {two!r}\n_NBRW_COVER = {self.rw_cover!r}\n_NBRW_TITLES = {self.rw_titles!r}\n"
                      f"{COVER_LANG_RT}display(IHTML(_nbcv))\n_nbread_end()")
        return mega.replace(COVER_MARK, cover_code), facts_en

    def report_german(self) -> None:
        """How many German table entries the build used, and which of the notebook's are unused."""
        unused = sorted(k for k in self.de_notebook if k not in self.used)
        listed = "; ".join(repr(k[:40]) for k in unused[:8])
        print("German: {} + {} table entries used{}".format(
            len(self.used & set(self.de_notebook)), len(self.used & set(self.de_toolkit)),
            f" — {len(unused)} UNUSED in chapters/de.txt: {listed}" if unused else ""))

    def short_cell(self, mega: str) -> tuple[str, str, list]:
        """slim, pack, then the short cell: head line, warning block, one line of cargo, its loader (step 4)."""
        from packz import pack
        from shortcell import NOTE_BLOCK, TITLE_ASCII, expand, short, visible_lines
        from slim import slim
        mega, packed = pack(slim(mega))
        full = "#@title " + mega[1:].lstrip() if mega.startswith("#") and not mega.startswith("#@title") else mega
        chunk = int(found(r"NB_CELL_CHUNK = (\d+)", self.template))
        full = TITLE_ASCII + full[full.index("\n"):]
        cell = short(full, full.split("\n")[:1], chunk=chunk, note=NOTE_BLOCK, ascii=True)
        assert expand(cell) == full and visible_lines(cell) <= (25 if not chunk else 27 + -(-len(cell) // chunk))
        return cell, mega, packed

    def metadata(self) -> dict:
        """metadata.digichemjn: id, titles, versions, catalogue topic and courses (from chapters/_setup.py)."""
        from katalog import notebook as catalogue_entry
        title = found(r'class="nbtitle-h"[^>]*>([^<]+)<', self.title)
        md = {"id": self.nb.id, "class": "nbid-" + self.nb.id, "title": title,
              "card": f'<div class="nbtitle-h">{title}</div>',
              "title_de": found(r'class="nbtitle-h"[^>]*>([^<]+)<', self.title_card_de),
              "version": self.nb_version, "toolkit": self.version,
              "cell": "short cell (E26.3): the code is the _NBZ line, zlib + base64; "
                      "toolkit/shortcell.py expand() gives it back"}
        entry = catalogue_entry("chapters")
        assert entry["id"] == self.nb.id, "set_notebook id differs from notebook.toml id"
        md.update(thema=entry["thema"], kurse=entry["kurse"])
        if entry.get("katalog_titel"):
            md.update(katalog_titel=entry["katalog_titel"],
                      katalog_titel_de=entry.get("katalog_titel_de") or entry["katalog_titel"])
        if not entry["fortschritt"]:       # n2: only where it is off, so the other notebooks stay as they are
            md["fortschritt"] = False
        return md

    def notebook_json(self, cell: str) -> dict:
        """The .ipynb: start line, the short cell with its still preview, metadata, licence (step 5)."""
        from card_facts import still_preview
        cells = [markdown_cell(start_line(self.nb)), code_cell(cell, hide=True)]
        line = re.sub(r"<[^>]+>", "", html.unescape(self.rw_cover["en"]["tl"])).split(" · ", 1)[-1]
        still = still_preview(self.rw_cover["en"], self.rw_titles["en"], line)
        assert "<button" not in still and "<script" not in still and "<style" not in still and "var(" not in still
        cells[1]["outputs"] = [{"output_type": "display_data", "metadata": {},
                                "data": {"text/html": still.splitlines(keepends=True) or [still],
                                         "text/plain": ["DigiChemJN — preview (not running yet). "
                                                        "Run this cell to start."]}}]
        meta = {"kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"},
                "language_info": {"name": "python", "codemirror_mode": {"name": "ipython", "version": 3},
                                  "file_extension": ".py", "mimetype": "text/x-python",
                                  "nbconvert_exporter": "python", "pygments_lexer": "ipython3"},
                "digichemjn": self.metadata(),
                "license": {"name": "CC BY-SA 4.0", "spdx": "CC-BY-SA-4.0",
                            "url": "https://creativecommons.org/licenses/by-sa/4.0/",
                            "scope": "text, figures and code of this notebook"}}
        return {"cells": cells, "metadata": meta, "nbformat": 4, "nbformat_minor": 4}

    def run(self) -> str:
        """Build the notebook and its dist/ packages; returns the .ipynb's file name."""
        from paket import ausgaenge
        from paketzelle import einbauen
        from shortcell import visible_lines
        cut = self.title.index('<div class="nbcover')
        title_card = self.title[self.title.index(">") + 1:cut]
        mega, facts = self.covers(self.mega_cell(title_card), title_card)
        cell, mega, packed = self.short_cell(mega)
        nb = self.notebook_json(cell)
        out = self.nb.file + "_v" + self.nb_version + ".ipynb"
        with open(out, "w") as fh:
            json.dump(nb, fh, ensure_ascii=False, indent=1)
        print(f"formulas: {self.n_pre} typeset by the build, {self.n_rt} at run time (seed-dependent)")
        print(f"packed: {len(packed)} blocks, {sum(r[1] for r in packed)} -> {sum(r[2] for r in packed)} bytes")
        print(f"short cell: {visible_lines(cell)} lines, {len(cell)} chars (cargo of {len(mega)} chars)")
        print("built", out, "with", len(nb["cells"]), "cells;", len(mega), "chars in the mega-cell;", facts["line"])
        md = nb["metadata"]["digichemjn"]
        ausgaenge(out, md, dist=DIST, lesen_html=os.path.join(TOOLKIT, "reader", "js", "hull", "lesen.html.in"),
                  lader_js=os.path.join(TOOLKIT, "reader", "js", "hull", "lader.js"))
        einbauen(out, md)
        return out


def notebook_ids() -> list[str]:
    """Every folder in notebooks/ with a notebook.toml."""
    return sorted(d for d in os.listdir(NOTEBOOKS) if os.path.exists(os.path.join(NOTEBOOKS, d, "notebook.toml")))


def build_one(nb_id: str) -> str:
    """Build one notebook in this process."""
    folder = os.path.join(NOTEBOOKS, nb_id)
    if not os.path.exists(os.path.join(folder, "notebook.toml")):
        raise SystemExit(f"unknown notebook {nb_id!r} (known: {', '.join(notebook_ids())})")
    nb = Notebook.load(folder)
    if nb.id != nb_id:
        raise SystemExit(f"{folder}/notebook.toml: id {nb.id!r} differs from the folder name")
    sys.path.insert(0, TOOLKIT)
    sys.dont_write_bytecode = True
    os.chdir(folder)
    return Builder(nb).run()


def main(argv: list[str]) -> int:
    """Command line: one id builds here, several ids or 'all' build one process each."""
    ids = notebook_ids() if argv == ["all"] else argv
    if not ids:
        print(__doc__)
        return 2
    if len(ids) == 1:
        build_one(ids[0])
        return 0
    for nb_id in ids:
        subprocess.run([sys.executable, os.path.abspath(__file__), nb_id], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
