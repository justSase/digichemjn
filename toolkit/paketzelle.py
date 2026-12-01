"""E38 P3 (2026-10-27, Python) — THE CELL OF THE .ipynb SHOWS THE PACKAGE (build side).

Auftrag E38 P3: „Zelle 2 der .ipynb zeigt das mitgelieferte Paket (Hülle + Inhalt eingebettet, gepackt), statt das
Dokument neu zu bauen.“ Measured 27.10. (Dirigent, Vorlage v1.83, JupyterLab 4.6.4): Run All → cover 6,1–6,4 s; the
kernel built the whole document (ipywidgets, matplotlib, every figure) on every run. Python now builds it ONCE, here:

  einbauen(nb_path, md)
      1. the built .ipynb (short cell, E26.3) runs once per language in a fresh kernel (paket.run_cell: seed of
         the build, all pictures, DIGICHEM_LAB=1 → the Lab document, DIGICHEM_READ_PAGE=ipynb → the reading line
         for a notebook) — the reading version is the kernel's own output;
      2. that output is cut into a skeleton per language (the hull blocks — <style>, code <script> — replaced by
         \\x00<n>\\x00) and ONE list of blocks (the same for both languages, else the build stops);
      3. package = {id, v, toolkit, seed, lang, title, doc {en, de}, blocks, fonts_css (the hull's fonts, data:
         URLs — toolkit/fonts, E38 P1, if present), daten (daten.json of these runs: paket.daten)};
         (daten.json in the output: .nbreading > script[type=application/json][data-nbrw-daten], VERTRAG-E38-js)
      4. the cell gets ONE more line, `_NBP = "<bz2 + base85>"` (R5; before: zlib + base64) (a Python program: _NBP_DATA = … + the runtime
         toolkit/paketzelle_lauf.py), and its last line runs that program instead of the cargo.
      5. E40 P1 (2026-10-27, Python; Sase 27.10. „Leser überall“, Auftrag E40 P1 „Ladung raus“): the DOWNLOAD .ipynb
         carries no cargo — the _NBZ line and its loader (_nbz_run) leave the cell, the cell is the package and nothing
         else (Vorlage v1.85: 0,84 MB, of it the cargo 0,46 MB). The Lab document (B) comes only from a build with
         DIGICHEM_LAB=1 (the Lab suites build it so): that cell keeps the cargo as in v1.85, and DIGICHEM_LAB=1 in its
         kernel draws the Lab document. The cargo is still needed DURING every build (the kernel runs of steps 1–3
         and paket.ausgaenge draw with it) — it is taken out of the written file only.
  The proof on every build: the program unpacks to itself, compiles, and its document for each language is
  the kernel's output character for character (the runtime's _nbp_html without fonts/daten).
The trust model stays: the saved output is the still preview (card_facts), no script until the cell runs."""
import base64, bz2, json, os, re, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
RUNTIME = os.path.join(HERE, "paketzelle_lauf.py")
# R5 (22.11.2026): base85 (5 Zeichen je 4 Bytes statt 4 je 3; Python ≥ 3.4, Standardbibliothek; ohne " und \\) und hinter
# einem Punkt die Schriften als rohe woff2-Bytes (sie sind schon gepackt: in zlib kosteten sie 3 % mehr). Alt: base64.
NBP = re.compile(r'^_NBP = "([0-9A-Za-z!#$%&()*+;<=>?@^_`{|}~.-]+)"$', re.M)
CALL = "_nbz_run(_NBZ, globals())"
# R5 (23.11.2026): bz2 statt zlib für die Zeile (ML 785 → 720 kB; zlib sieht nur 32 kB zurück, bz2 900 kB-Blöcke).
# bz2 gehört zur Standardbibliothek von CPython und ist in Pyodide 0.27.7 (JupyterLite) eingebaut (nicht ausgelagert
# wie lzma; gemessen: import bz2 + decompress im Browser). unpack() liest beides.
EXEC = ('exec(compile(__import__("bz2").decompress(__import__("base64").b85decode(_NBP.split(".")[0])).decode(), '
        '"<digichemjn:paket>", "exec"), globals())')
LANGS = ("en", "de")


def skeleton(h):
    """kernel output → (skeleton with \\x00n\\x00 for each hull block, [block texts])."""
    import paket
    out, blocks, last = [], [], 0
    for a, b, kind, attrs, body in paket._blocks(h):
        if kind == "script" and paket.is_data_script(attrs):
            continue
        out.append(h[last:a])
        out.append("\x00%d\x00" % len(blocks))
        blocks.append(h[a:b])
        last = b
    out.append(h[last:])
    return "".join(out), blocks


# R5 (22.11.2026, Werkstatt R5-Notebooks, Python) — BEIDE SPRACHEN TEILEN SICH, WAS GLEICH IST (Sase: Download
# ≤ 800 000 B je Notebook). Gemessen an Complex v1.87: Dokument en 704 kB + de 705 kB, gepackt zusammen 427 kB — zlib
# sieht nur 32 kB zurück, die deutsche Fassung kostet also so viel wie die englische, obwohl ihre 66 Abbildungen
# Zeichen für Zeichen dieselben sind; die Bilder der Regler (data-z) sind schon einmal gepackt und base64 (zweimal
# gepackt spart nichts). Format /2: `teile` = die Stücke beider Fassungen in einer Reihe, `rezept` = je Sprache die
# Nummern der Stücke; ["z", [...]] = ein data-z-Wert, den die Laufzeit aus seinen Stücken wieder packt (zlib 9 +
# base64, wie der Kernel). Gleiche Stücke (eine Abbildung, ein Bild eines Reglers) stehen einmal da; ungleiche
# stehen abwechselnd en/de in Stücken von 8 000 Zeichen, so findet zlib das Gegenstück im Fenster. Der Beweis bleibt:
# die Laufzeit setzt jede Fassung Zeichen für Zeichen wieder zusammen (einbauen). Passen die Fassungen nicht
# zueinander (andere Zahl von Abbildungen), gilt das alte Format /1 (doc je Sprache) — nie ein falsches Dokument.
_GROSS = re.compile(r"(<svg\b.*?</svg>)|data-z='([A-Za-z0-9+/=]*)'", re.S)
_SVG = re.compile(r"(<svg\b.*?</svg>)", re.S)
STUECK = 8000


def _zb64(t):
    return base64.b64encode(zlib.compress(t.encode("utf-8"), 9)).decode("ascii")


def _stuecke(doc):
    """doc → [(art, text)]: art "t" Text, "s" eine Abbildung, "z" ein data-z-Wert als [(art, text)] (ausgepackt)."""
    out, last = [], 0
    for m in _GROSS.finditer(doc):
        out.append(("t", doc[last:m.start()]))
        if m.group(1):
            out.append(("s", m.group(1)))
        else:
            try:
                raw = zlib.decompress(base64.b64decode(m.group(2))).decode("utf-8")
            except Exception:
                raw = None
            if raw is None or _zb64(raw) != m.group(2):      # nicht Zeichen für Zeichen wieder zu packen: bleibt Text
                out.append(("t", m.group(0)))
            else:
                out.append(("t", "data-z='"))
                out.append(("z", [("s" if k % 2 else "t", q) for k, q in enumerate(_SVG.split(raw))]))
                out.append(("t", "'"))
        last = m.end()
    out.append(("t", doc[last:]))
    return out


def _arten(st):
    return [(a, _arten(t) if a == "z" else None) for a, t in st]


def teilen(docs):
    """{lang: doc} → (teile, {lang: rezept}) oder None, wenn die Fassungen nicht gleich gebaut sind."""
    langs = list(docs)
    st = {l: _stuecke(docs[l]) for l in langs}
    # ein Regler, dessen Bilder je Sprache anders zählen (Start: 5 gegen 6), bleibt gepackt, wie der Kernel ihn schrieb
    if len({len(st[l]) for l in langs}) == 1:
        for k in range(len(st[langs[0]])):
            its = [st[l][k] for l in langs]
            if all(a == "z" for a, _ in its) and len({repr(_arten(t)) for _, t in its}) > 1:
                for l in langs:
                    st[l][k] = ("t", _zb64("".join(t for _, t in st[l][k][1])))
    if any(_arten(st[l]) != _arten(st[langs[0]]) for l in langs):
        return None
    teile, nr, rez = [], {}, {l: [] for l in langs}

    def put(t):
        if t not in nr:
            nr[t] = len(teile)
            teile.append(t)
        return nr[t]

    def paar(items, ziel):                   # items: {lang: (art, text)} an derselben Stelle
        a0 = items[langs[0]][0]
        if a0 == "z":                        # die Bilder eines Reglers: was ein Bild mit einem früheren gemein hat
            sub = {l: [] for l in langs}     # (Achsen, Beschriftung, Punkte, die bleiben), steht als ["p", ab, n]
            S, ix = {l: "" for l in langs}, {l: {} for l in langs}      # = n Zeichen ab Stelle ab des schon Gebauten
            for k in range(len(items[langs[0]][1])):
                it = {l: items[l][1][k] for l in langs}
                if it[langs[0]][0] == "s":
                    ops = {l: _bezug(it[l][1], S[l], ix[l]) for l in langs}
                    if [len(o) for o in ops.values()] == [len(ops[langs[0]])] * len(langs) and all(
                            [type(x) for x in ops[l]] == [type(x) for x in ops[langs[0]]] for l in langs):
                        for q in range(len(ops[langs[0]])):
                            if isinstance(ops[langs[0]][q], str):
                                paar({l: ("s", ops[l][q]) for l in langs}, sub)
                            else:
                                for l in langs:
                                    sub[l].append(["p", ops[l][q][0], ops[l][q][1]])
                    else:
                        for l in langs:
                            for x in ops[l]:
                                if isinstance(x, str):
                                    paar({l2: ("s", x) for l2 in langs}, {l2: (sub[l] if l2 == l else []) for l2 in langs})
                                else:
                                    sub[l].append(["p", x[0], x[1]])
                else:
                    paar(it, sub)
                for l in langs:
                    t = it[l][1]
                    if it[l][0] == "s":
                        for m in re.finditer("<", t):
                            key = t[m.start():m.start() + ANKER]
                            if len(key) == ANKER and key not in ix[l]:
                                ix[l][key] = len(S[l]) + m.start()
                    S[l] += t
            for l in langs:
                ziel[l].append(["z", sub[l]])
            return
        txt = {l: items[l][1] for l in langs}
        if len(set(txt.values())) == 1 or a0 == "s" and len(txt[langs[0]]) < 400:
            for l in langs:
                ziel[l].append(put(txt[l]))
            return
        n = max(len(t) for t in txt.values())
        for q in range(0, n, STUECK):
            for l in langs:
                c = txt[l][q:q + STUECK]
                if c:
                    ziel[l].append(put(c))

    for k in range(len(st[langs[0]])):
        paar({l: st[l][k] for l in langs}, rez)
    return teile, rez


ANKER, BEZUG = 64, 300


def _bezug(t, S, ix):
    """t → [Text | (ab, n)]: Strecken ≥ BEZUG Zeichen, die schon in S stehen (an einem Tag beginnend, über ix gefunden),
    als Verweis; der Rest als Text."""
    ops, i, lit, n = [], 0, 0, len(t)
    while 0 <= i < n:
        j = ix.get(t[i:i + ANKER]) if t[i] == "<" else None
        if j is not None:
            L = _gleich(S, j, t, i, min(n - i, len(S) - j))
            if L >= BEZUG:
                if lit < i:
                    ops.append(t[lit:i])
                ops.append((j, L))
                i = lit = i + L
                continue
        i = t.find("<", i + 1)
    if lit < n:
        ops.append(t[lit:])
    return ops


def _gleich(a, ai, b, bi, most):
    """Wie viele Zeichen ab a[ai] und b[bi] gleich sind (höchstens most): erst verdoppeln, dann halbieren."""
    k = 1
    while k < most and a[ai:ai + 2 * k] == b[bi:bi + 2 * k]:
        k *= 2
    lo, hi = min(k, most) if a[ai:ai + k] == b[bi:bi + k] else 0, min(2 * k, most)
    while lo < hi:
        m = (lo + hi + 1) // 2
        if a[ai:ai + m] == b[bi:bi + m]:
            lo = m
        else:
            hi = m - 1
    return lo


def _gemein(a, b):
    """Länge des gemeinsamen Anfangs zweier Texte."""
    lo, hi = 0, min(len(a), len(b))
    while lo < hi:
        m = (lo + hi + 1) // 2
        if a[:m] == b[:m]:
            lo = m
        else:
            hi = m - 1
    return lo


def bauen_doc(teile, rezept):
    """Die Umkehrung (dieselbe Regel wie paketzelle_lauf._nbp_doc)."""
    out = []
    for it in rezept:
        if isinstance(it, int):
            out.append(teile[it])
        elif it[0] == "z":
            out.append(_zb64(bauen_doc(teile, it[1])))
        else:
            s = "".join(out)
            out = [s, s[it[1]:it[1] + it[2]]]
    return "".join(out)


def fonts_css():
    """@font-face of the embedded fonts as data: URLs (E38 P1, toolkit/fonts; 20.11.2026 digi: Newsreader, Instrument Sans,
    JetBrains Mono — latin only, paket.FONTS `einbetten`) — "" without them."""
    import paket
    if not hasattr(paket, "fonts_css_data"):
        return ""
    return paket.fonts_css_data()


def program(data):
    rt = open(RUNTIME, encoding="utf-8").read()
    return ("# DigiChemJN %s - the package of this notebook (E38 P3, toolkit/paketzelle.py)\n"
            "_NBP_DATA = %r\n%s\n_nbp_main(globals())\n" % (data.get("v"), data, rt))


# R5 (22.11.2026, Python) — LANGE WIEDERHOLUNGEN ALS VERWEIS (Sase: ≤ 800 000 B). zlib sieht 32 kB zurück; was weiter
# vorn schon einmal steht (dieselbe Abbildung eines anderen Reglers, Achsen, Glyphen der Formeln, Prüf-Code in
# Dokument und daten.json), zahlt es noch einmal. Vor zlib geht das Programm deshalb einmal durch: jede Strecke ab
# einem Anker (< " oder Zeilenende) von ≥ LZ_MIN Bytes, die weiter vorn schon steht, wird (ab, Länge) — die Bytes
# des schon Gebauten. Die Stufe 1 in der Zelle ist dieses Programm: eine Liste und neun Zeilen, die sie auflösen.
LZ_ANKER, LZ_MIN = 32, 120
_LZA = re.compile(rb'[<"\n]')


def lz(b):
    """bytes → [str | (ab, n)]; Verweise enden auf einer UTF-8-Grenze, so ist jedes Textstück gültiges UTF-8."""
    ops, ix, i, lit, n, done = [], {}, 0, 0, len(b), 0
    while 0 <= i < n:
        for m in _LZA.finditer(b, done, i):
            k = b[m.start():m.start() + LZ_ANKER]
            if len(k) == LZ_ANKER and k not in ix:
                ix[k] = m.start()
        done = max(done, i)
        j = ix.get(b[i:i + LZ_ANKER])
        if j is not None:
            L = _gleich(b, j, b, i, min(n - i, i - j))
            while L and i + L < n and (b[i + L] & 0xC0) == 0x80:
                L -= 1
            if L >= LZ_MIN:
                if lit < i:
                    ops.append(b[lit:i].decode("utf-8"))
                ops.append((j, L))
                i = lit = i + L
                continue
        m = _LZA.search(b, i + 1)
        i = m.start() if m else n
    if lit < n:
        ops.append(b[lit:].decode("utf-8"))
    return ops


def lz_aus(ops):
    b = bytearray()
    for x in ops:
        if x.__class__ is str:
            b += x.encode("utf-8")
        else:
            b += b[x[0]:x[0] + x[1]]
    return b.decode("utf-8")


STUFE1 = ('# DigiChemJN %s - the package of this notebook (E38 P3; R5: long repeats as references, toolkit/paketzelle.py)\n'
          'def _nbp_aus(o):\n'
          '    b = bytearray()\n'
          '    for x in o:\n'
          '        if x.__class__ is str:\n'
          '            b += x.encode("utf-8")\n'
          '        else:\n'
          '            b += b[x[0]:x[0] + x[1]]\n'
          '    return b.decode("utf-8")\n'
          'exec(compile(_nbp_aus(%r), "<digichemjn:paket>", "exec"), globals())\n'
          'del _nbp_aus\n')


def stufe1(prog, v=""):
    ops = lz(prog.encode("utf-8"))
    if lz_aus(ops) != prog:
        raise SystemExit("paketzelle: the references do not give the program back")
    return STUFE1 % (v, ops)


def _stufe1_aus(t):
    """Stufe 1 → das Programm (ohne es auszuführen: die Liste ist ein Literal)."""
    import ast
    if "def _nbp_aus(o):" not in t:
        return t                                        # Paket vor R5: das Programm selbst
    i = t.index("exec(compile(_nbp_aus(") + len("exec(compile(_nbp_aus(")
    j = t.rindex('), "<digichemjn:paket>", "exec"), globals())')
    return lz_aus(ast.literal_eval(t[i:j]))


def unpack(cell):
    m = NBP.search(cell)
    if not m:
        return None
    z = m.group(1).split(".")[0]
    try:
        raw = base64.b85decode(z)
    except ValueError:
        raw = base64.b64decode(z)
    return _stufe1_aus((bz2.decompress(raw) if raw[:3] == b"BZh" else zlib.decompress(raw)).decode("utf-8"))


def schriften(cell):
    """Die rohen Schriften hinter dem Punkt (R5) — b"" ohne."""
    m = NBP.search(cell)
    t = m.group(1).split(".") if m else []
    return base64.b85decode(t[1]) if len(t) > 1 else b""


_WOFF = re.compile(r"(url\(data:font/woff2;base64,)([A-Za-z0-9+/=]+)(\))")


def schriften_raus(blocks):
    """Die woff2 aus dem Schriften-Block: (Blöcke mit \\x02k\\x02 statt base64, rohe Bytes, Längen)."""
    out, roh, lens = [], [], []
    for bl in blocks:
        if "data-digichemjn-fonts" in bl[:80]:
            def put(m):
                b = base64.b64decode(m.group(2))
                if base64.b64encode(b).decode("ascii") != m.group(2):
                    return m.group(0)
                roh.append(b); lens.append(len(b))
                return m.group(1) + "\x02%d\x02" % (len(lens) - 1) + m.group(3)
            bl = _WOFF.sub(put, bl)
        out.append(bl)
    return out, b"".join(roh), lens


def lab_build():
    """E40 P1: a build with DIGICHEM_LAB=1 writes the Lab variant (cargo kept); every other build the download."""
    return os.environ.get("DIGICHEM_LAB") == "1"


def cell_with(cell, prog, lab=True, fonts=b"", v=""):
    """The short cell with the package line after the cargo and the last call running the package.
    lab=False (E40 P1, the download): the cargo line and its loader leave the cell — package line + its call only.
    R5: the line is base85 of bz2 of stage 1 (stufe1) and, after a dot, the raw fonts (base85)."""
    z = base64.b85encode(bz2.compress(stufe1(prog, v).encode("utf-8"), 9)).decode("ascii")
    if fonts:
        z += "." + base64.b85encode(fonts).decode("ascii")
    lines = cell.split("\n")
    i = next(n for n, l in enumerate(lines) if l.startswith("_NBZ = "))
    if lines[i] != lines[i].rstrip() or lines[i].endswith("("):
        raise SystemExit("paketzelle: the cargo is not one line (NB_CELL_CHUNK > 0 is not supported here)")
    if lines.count(CALL) != 1:
        raise SystemExit("paketzelle: the cell's last call %r not found once" % CALL)
    lines.insert(i + 1, '_NBP = "%s"' % z)
    j = lines.index(CALL)
    lines[j] = EXEC
    if not lab:                                         # E40 P1: _NBZ and def _nbz_run(…) … out, nothing else
        if not (lines[i + 2].startswith("def _nbz_run(") and all(l.startswith("    ") for l in lines[i + 3:j])):
            raise SystemExit("paketzelle: the cargo's loader is not where shortcell.LOADER puts it")
        del lines[i + 2:j]
        del lines[i]
    new = "\n".join(lines)
    if unpack(new) != prog or schriften(new) != fonts:
        raise SystemExit("paketzelle: the package does not unpack to the program")
    # 29.11.2026 (Werkstatt N, Runde 5): die Daten in _NBP sind Base85 — „_NBZ“ kann darin zufällig vorkommen (gemessen: Start, v1.89u).
    # Geprüft wird darum jede Zeile außer der Datenzeile.
    ohne_daten = "\n".join(l for l in new.split("\n") if not l.startswith('_NBP = "'))
    if not lab and ("_NBZ" in ohne_daten or "_nbz_run" in ohne_daten):
        raise SystemExit("paketzelle: the download cell still names the cargo")
    return new


def einbauen(nb_path, md, log=print, lab=None):
    import paket
    lab = lab_build() if lab is None else lab
    nb = json.load(open(nb_path, encoding="utf-8"))
    ci = next(n for n, c in enumerate(nb["cells"]) if c["cell_type"] == "code")
    cell = "".join(nb["cells"][ci]["source"])
    if NBP.search(cell):
        raise SystemExit("paketzelle: the cell carries a package already")
    runs, blocks, sec = {}, None, {}
    for lang in LANGS:
        h, k, s = paket.run_cell(nb_path, lang, extra_env={"DIGICHEM_READ_PAGE": "ipynb"})
        sk, bl = skeleton(h)
        if blocks is None:
            blocks = bl
        elif bl != blocks:
            raise SystemExit("paketzelle: the hull blocks differ between the languages (%s)" % lang)
        runs[lang] = (sk, k, h)
        sec[lang] = s
    k_en = runs["en"][1]
    doc_en = paket.split_huelle(runs["en"][2], md["id"], md["toolkit"])[0]
    try:
        daten = paket.daten(doc_en, k_en, runs["de"][1])
    except TypeError:                                   # paket.daten without the second run (before E38 P2)
        daten = paket.daten(doc_en, k_en)
    geteilt = teilen({l: runs[l][0] for l in LANGS})          # R5: Format /2, siehe teilen()
    if geteilt and all(bauen_doc(geteilt[0], geteilt[1][l]) == runs[l][0] for l in LANGS):
        doc = {"format": "digichemjn-paketzelle/2", "teile": geteilt[0], "rezept": geteilt[1]}
    else:
        doc = {"format": "digichemjn-paketzelle/1", "doc": {l: runs[l][0] for l in LANGS}}
    data = dict(doc, **{"id": md["id"], "v": md["version"], "toolkit": md["toolkit"],
            "seed": k_en.get("seed"), "lang": "en", "title": {"en": md.get("title"), "de": md.get("title_de")},
            "blocks": blocks,
            # 20.11.2026 (D3): the kernel's reading version carries digi's fonts itself (_nbread_fonts, one of the
            # blocks) — then the package does not add them a second time
            "fonts_css": "" if "data-digichemjn-fonts" in runs["en"][2] else fonts_css(), "daten": daten})
    data["blocks"], fonts, lens = schriften_raus(data["blocks"])     # R5: the fonts as raw bytes after the dot
    if lens:
        data["schriften"] = lens
    prog = program(data)
    compile(prog, "<digichemjn:paket>", "exec")
    # the proof: the runtime puts the kernel's output back together, character for character
    g = {"__name__": "_nbp_proof", "_NBP": "x." + base64.b85encode(fonts).decode("ascii")}
    exec(compile(prog.replace("\n_nbp_main(globals())\n", "\n"), "<digichemjn:paket>", "exec"), g)
    for lang in LANGS:
        d0 = dict(data, fonts_css="", daten=None)
        if g["_nbp_html"](d0, lang) != runs[lang][2] + g["_NBP_RAHMEN"]:
            raise SystemExit("paketzelle: the package's %s document is not the kernel's output" % lang)
    new = cell_with(cell, prog, lab=lab, fonts=fonts, v=md["version"])
    if not all(l.isascii() for l in new.split("\n") if not l.startswith("_NBZ = ")):
        raise SystemExit("paketzelle: the visible cell is not ASCII")
    nb["cells"][ci]["source"] = new.splitlines(keepends=True)
    nb["metadata"].setdefault("digichemjn", {})["cell"] = (
        "package cell (E38 P3): _NBP = zlib + base64 of the program that shows the built document "
        "(toolkit/paketzelle.py); _NBZ = the cargo, run with DIGICHEM_LAB=1 (toolkit/shortcell.py expand())" if lab else
        "package cell (E38 P3, E40 P1): _NBP = zlib + base64 of the program that shows the built document "
        "(toolkit/paketzelle.py); no cargo - the Lab document comes from a build with DIGICHEM_LAB=1")
    json.dump(nb, open(nb_path, "w"), ensure_ascii=False, indent=1)
    zb = len(NBP.search(new).group(1))
    log(("package cell (Lab variant, cargo kept - DIGICHEM_LAB=1): " if lab else
         "package cell (download, no cargo - E40 P1): ") + data["format"][-2:] + " · "
        + ("%d Stücke %d Zeichen · " % (len(data["teile"]), sum(len(t) for t in data["teile"])) if "teile" in data else "")
        + "%d chars package (program %d chars: documents %s, blocks %d, fonts %d, daten %d) · "
        "kernel %s · .ipynb %d bytes"
        % (zb, len(prog), "/".join("%d" % len(runs[l][0]) for l in LANGS), sum(len(b) for b in blocks),
           len(data["fonts_css"]), len(json.dumps(daten, ensure_ascii=False)),
           " + ".join("%s %.1f s" % (l, sec[l]) for l in LANGS), os.path.getsize(nb_path)))
    return {"zeichen": zb, "programm": len(prog), "datei": os.path.getsize(nb_path)}
