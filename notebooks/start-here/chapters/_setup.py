# ---------------------------------------------------------------------------
# DigiChemJN · Notebook 0 — "Start here" — domain setup
# n2 (27.12.2026, Sase): a guided tour through the reader (tour=True), on five short chapters with real content
# (law of Lambert and Beer). Before: seven chapters of text about the notebooks.
# ---------------------------------------------------------------------------

use_profile("biophysics")
set_notebook("start-here", "Introduction to digi Notebooks")

set_metadata(
    thema="start.start-here",                # E39a: Katalog-Schlüssel (vorläufig, Nutzer entscheidet)
    kurse=[],
    fortschritt=False,                       # n2 (Sase 27.12.2026): trying out only, nothing is counted or stored
    tour=True,                               # the reader's guided tour (19-tour.js)
    title="Introduction to digi Notebooks",
    subtitle="A short tour: try every part once",
    authors=["Samuel Wiese"],
    institution="Fakultät für Chemie und Pharmazie, Albert-Ludwigs-Universität Freiburg",
    licence="CC BY-SA 4.0",
    licence_url="https://creativecommons.org/licenses/by-sa/4.0/",
    version=NB_VERSION,
    date="2026-12",
    doi="",
    repo="https://github.com/justSase/digichemjn",
    audience="Everyone opening a digiChemJN notebook for the first time — students and teaching staff alike",
    prerequisites="None. No programming, no account.",
    prerequisites_de="Keins. Kein Programmieren, kein Konto.",   # R9: Vorwissen auf Deutsch (Startseite der App)
    # duration: not typed — time_budget() counts it (refs.py writes it in)
    keywords=["OER", "Jupyter", "digiChemJN", _nbL("guided tour", "Führung"), "absorbance", _nbL("law of Lambert and Beer", "Lambert-Beer-Gesetz")],
    source="digiChemJN toolkit, chapter_template.py (TOOLKIT_VERSION %s)" % TOOLKIT_VERSION,
)

# --- personal task values --------------------------------------------------
ST_SEED = notebook_seed(int(_NBID, 16) % 100000)
ST_MODE = notebook_mode()          # R3 · 18: read once, before the first chapter
_rng = np.random.default_rng(ST_SEED)
TV = dict(c3=float(_rng.choice([0.08, 0.12, 0.14, 0.16, 0.18])),      # mmol/L, chapter 3 (ε = 5, d = 1)
          a4=float(_rng.choice([0.4, 0.6, 0.7, 0.8, 0.9])))           # measured A, chapter 4 (ε = 5, d = 2)

register_goals([
 ("K2", "basic", "find your way in a digiChemJN notebook"),
 ("K3", "basic", "compute the absorbance of a solution"),
 ("K3", "basic", "find a concentration from a measured absorbance"),
 ("K3", "intermediate", "write a formula as a Python function"),
])

# (key, short label, chapter anchor, name on the timeline)
register_tasks([
    ("t3", "3 · absorbance",    "ch3", "The absorbance"),
    ("t4", "4 · concentration", "ch4", "The concentration"),
    ("t5", "5 · doubling",      "ch5", "Double c and d"),
])

set_time_rule(chapter=1, task=1, figure=1, coding=2)

QUIZ = []

# --- bibliography ----------------------------------------------------------
BIB = {
 1: 'IUPAC, “Beer–Lambert law”, <i>Compendium of Chemical Terminology</i> (the “Gold Book”). '
    'DOI: <a href="https://doi.org/10.1351/goldbook.B00626" target="_blank">10.1351/goldbook.B00626</a>',
}

# n2 (27.12.2026, Sase): "Das Wichtigste" at the end of each chapter, English and German side by side
register_keypoints({
 1: [_nbL("The absorbance is A = ε · c · d.",
          "Die Absorbanz ist A = ε · c · d."),
     _nbL("Twice the concentration gives twice the absorbance.",
          "Doppelte Konzentration ergibt doppelte Absorbanz.")],
 2: [_nbL("The absorbance grows evenly with the concentration.",
          "Die Absorbanz wächst gleichmäßig mit der Konzentration."),
     _nbL("At A = 1 a tenth of the light gets through, at A = 2 a hundredth.",
          "Bei A = 1 kommt ein Zehntel des Lichts durch, bei A = 2 ein Hundertstel.")],
 3: [_nbL("With ε, c and d you predict what a photometer shows.",
          "Mit ε, c und d sagst du vorher, was ein Photometer zeigt."),
     _nbL("The units cancel, so the absorbance has none.",
          "Die Einheiten kürzen sich weg, die Absorbanz hat keine.")],
 4: [_nbL("Rearranged, the formula gives the concentration: c = A / (ε · d).",
          "Umgestellt liefert die Formel die Konzentration: c = A / (ε · d)."),
     _nbL("One measurement is enough when ε and d are known.",
          "Eine Messung genügt, wenn ε und d bekannt sind.")],
 5: [_nbL("A formula becomes a function that you can use again and again.",
          "Aus einer Formel wird eine Funktion, die du immer wieder nutzen kannst."),
     _nbL("If you double two factors, the product becomes four times as large.",
          "Verdoppelst du zwei Faktoren, wird das Produkt viermal so groß.")],
})

notebook_start()
