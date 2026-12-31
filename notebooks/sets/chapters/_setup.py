# ---------------------------------------------------------------------------
# DigiChemJN · Sets — domain setup
# Source of the content: L. Heidinger, "Principles of Biophysics &
# Computational methods", Univ. Freiburg, script 2025 V6.1,
# section 1.1 "Sets" (pp. 17-25).
# ---------------------------------------------------------------------------

use_profile("biophysics")
set_notebook("sets", "Sets")

set_metadata(
    thema="math.sets",                # E39a: Katalog-Schlüssel bereich.thema (eindeutig)
    kurse=[("ALU · Einführung in die Biophysik", "1.1")],
    title="Sets",
    subtitle="Principles of Biophysics & Computational methods, section 1.1",
    authors=["Samuel Wiese"],
    institution="Fakultät für Chemie und Pharmazie, Albert-Ludwigs-Universität Freiburg",
    licence="CC BY-SA 4.0",
    licence_url="https://creativecommons.org/licenses/by-sa/4.0/",
    version=NB_VERSION,
    date="2026-12",
    doi="",
    repo="https://github.com/justSase/digichemjn",
    audience="Pharmacy (state examination) and Master Chemistry",
    prerequisites="School algebra; no programming knowledge required",
    prerequisites_de="Schulalgebra; Programmierkenntnisse nicht nötig",   # R9: Vorwissen auf Deutsch (Startseite der App)
    # duration: not typed — time_budget() counts it (refs.py writes it in)
    keywords=[_nbL("sets", "Mengen"), "set operations", "De Morgan", "Cartesian product",
              "number sets", "binomial coefficient", "OER", "Jupyter", "DigiChemJN"],
    source="L. Heidinger, Principles of Biophysics & Computational methods, "
           "Univ. Freiburg, script 2025 V6.1, section 1.1 (pp. 17–25)",
)

# --- personal task values -------------------------------------------------
SET_SEED = notebook_seed(int(_NBID, 16) % 100000)
SET_MODE = notebook_mode()        # R3 · 18: calc / code / both, read once before the first chapter
_rng = np.random.default_rng(SET_SEED)


def _pick(lo, hi, n):
    """n distinct integers from [lo, hi], sorted."""
    return sorted(int(v) for v in _rng.choice(range(lo, hi + 1), size=n, replace=False))


# Two overlapping sets the reader carries through the whole notebook. The
# overlap is forced to be non-empty and not everything, so ∩, ∪ and \ all say
# something different — an exercise whose answer is ∅ teaches nothing.
_pool = list(range(1, 13))
_A = sorted(int(v) for v in _rng.choice(_pool, size=6, replace=False))
_rest = [v for v in _pool if v not in _A]
_shared = sorted(int(v) for v in _rng.choice(_A, size=int(_rng.integers(2, 4)), replace=False))
_only_b = sorted(int(v) for v in _rng.choice(_rest, size=3, replace=False))
_B = sorted(_shared + _only_b)

TV = dict(
    A=_A, B=_B, M=_pool,
    dice=int(_rng.integers(4, 9)),          # faces on the die, for the product
    coin=int(_rng.integers(2, 4)),          # sides of the second set
    n_sum=int(_rng.integers(4, 9)),         # upper limit of the sum
    m_sum=int(_rng.integers(1, 4)),         # lower limit of the sum
    fact=int(_rng.integers(4, 8)),          # n!
    n_ch=int(_rng.integers(6, 11)),         # n choose k
    k_ch=int(_rng.integers(2, 5)),
)
# k must be smaller than n, whatever the seed handed us
if TV["k_ch"] >= TV["n_ch"]:
    TV["k_ch"] = max(2, TV["n_ch"] - 2)
if TV["m_sum"] >= TV["n_sum"]:
    TV["m_sum"] = 1


def setstr(s):
    """A set the way the script writes it: {1, 2, 3}."""
    return "{" + ", ".join(str(int(v)) for v in sorted(s)) + "}"


_seed_html = (
    "<div style='margin-top:10px;font-size:.94em'>Your personal numbers come from the "
    "seed <b>%d</b>. The same seed always gives the same numbers, so any result you "
    "write down stays reproducible — you can pin or change it in the ⚙ drawer of the "
    "panel.</div>" % SET_SEED)

# --- learning goals: (K level, level, text) — title card, the table in teaches.py and the OER record (R5: were in
# teaches.py; one source now, as in Complex)
register_goals([
 ("K3", "basic", "state what a set is and decide whether a given set is finite, "
                 "countably infinite or uncountable"),
 ("K3", "basic", "read and write the symbols ∈, ∉, ⊂, ∩, ∪, \\, ᶜ, ∅ and # correctly"),
 ("K4", "intermediate", "compute intersection, union, difference and complement of "
                        "concrete sets and say which of them are disjoint"),
 ("K4", "intermediate", "count the elements of a Cartesian product and explain why the "
                        "counts multiply"),
 ("K5", "intermediate", "apply the commutative, associative, distributive and De Morgan "
                        "rules, and verify one of them on an example rather than trusting it"),
 ("K3", "advanced", "place a number in ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ and name what each step adds, "
                    "and write an interval as a set with the right kind of bracket"),
 ("K4", "advanced", "evaluate Σ, Π, n! and the binomial coefficient, and explain why "
                    "'6 from 49' divides by 6! — that is, when order does not count"),
])

# --- the tasks, declared up front so the progress strip is complete: (key, short label, chapter anchor, name on
# the timeline). E25.l as in Complex: multiple choice and own data are not built for now (quiz.py, byod.py stay).
register_tasks([
    ("t1", "1 · what a set is",   "ch1", "Elements and subsets of A"),
    ("t2", "2 · ∩ ∪ and \\",      "ch2", "Counting ∩, ∪ and \\"),
    ("t3", "3 · how many",        "ch3", "Size of a Cartesian product"),
    ("t4", "4 · De Morgan",       "ch4", "A complement by De Morgan"),
    ("t5", "5 · number sets",     "ch5", "The smallest number set"),
    ("t6", "6 · Σ and Π",         "ch6", "A sum and a factorial"),
    ("t7", "7 · choose",          "ch7", "Ordered and unordered choices"),
])

# --- minutes per element for the time budget (title card, OER): the standard values
set_time_rule(chapter=3, task=5, figure=2, coding=10)

# --- bibliography ---------------------------------------------------------
BIB = {
 1: 'L. Heidinger, <i>Principles of Biophysics &amp; Computational methods</i>, '
    'Albert-Ludwigs-Universität Freiburg, script 2025 V6.1, section 1.1 “Sets”, pp. 17–25.',
 2: 'P. R. Halmos, <i>Naive Set Theory</i>, Springer, 1974. ISBN 978-0-387-90092-6.',
 3: 'K. F. Riley, M. P. Hobson, S. J. Bence, <i>Mathematical Methods for Physics and '
    'Engineering</i>, 3rd ed., Cambridge University Press, 2006.',
 4: 'IUPAC-IUBMB Joint Commission on Biochemical Nomenclature, “Nomenclature and symbolism '
    'for amino acids and peptides”, <i>Pure Appl. Chem.</i> <b>56</b>, 595–624 (1984). '
    'DOI: <a href="https://doi.org/10.1351/pac198456050595" target="_blank">10.1351/pac198456050595</a>',
 5: 'M. D. Wilkinson et al., “The FAIR Guiding Principles for scientific data management and '
    'stewardship”, <i>Sci. Data</i> <b>3</b>, 160018 (2016). '
    'DOI: <a href="https://doi.org/10.1038/sdata.2016.18" target="_blank">10.1038/sdata.2016.18</a>',
}

# the title page is the first bar on the timeline
# n2 (27.12.2026, Sase): "Das Wichtigste" at the end of each chapter, English and German side by side
register_keypoints({
 1: [_nbL("For every object it is determined whether it is an element of a set or not.",
          "Für jedes Objekt steht fest, ob es Element einer Menge ist oder nicht."),
     _nbL("The order of the elements has no meaning, and each element occurs once.",
          "Die Reihenfolge der Elemente hat keine Bedeutung, und jedes Element kommt einmal vor."),
     _nbL("A set with n elements has 2ⁿ subsets.",
          "Eine Menge mit n Elementen hat 2ⁿ Teilmengen.")],
 2: [_nbL("∩ means in both, ∪ in at least one, \\ in the first but not in the second.",
          "∩ heißt in beiden, ∪ in mindestens einer, \\ in der ersten, aber nicht in der zweiten."),
     _nbL("The complement needs a surrounding set.",
          "Das Komplement braucht eine Grundmenge."),
     _nbL("#(A ∪ B) = #A + #B − #(A ∩ B): the shared elements are subtracted once.",
          "#(A ∪ B) = #A + #B − #(A ∩ B): Die gemeinsamen Elemente werden einmal abgezogen.")],
 3: [_nbL("The Cartesian product contains all ordered pairs.",
          "Das kartesische Produkt enthält alle geordneten Paare."),
     _nbL("Its number of elements is the product of the two numbers.",
          "Die Zahl seiner Elemente ist das Produkt der beiden Anzahlen."),
     _nbL("The number of combinations grows exponentially: 20 amino acids give 3.2 million peptides of length 5.",
          "Die Zahl der Kombinationen wächst exponentiell: 20 Aminosäuren ergeben 3,2 Millionen Peptide der Länge 5.")],
 4: [_nbL("∩ and ∪ are commutative, associative and distributive.",
          "∩ und ∪ sind kommutativ, assoziativ und distributiv."),
     _nbL("De Morgan: a complement turns ∪ into ∩ and ∩ into ∪.",
          "De Morgan: Ein Komplement macht aus ∪ ein ∩ und aus ∩ ein ∪.")],
 5: [_nbL("Subtraction is always possible in ℤ, division by numbers other than 0 in ℚ; ℝ is complete.",
          "In ℤ ist die Subtraktion immer möglich, in ℚ die Division durch Zahlen außer 0; ℝ ist vollständig."),
     _nbL("A square bracket includes the endpoint, a round one does not.",
          "Eine eckige Klammer schließt den Randpunkt ein, eine runde nicht."),
     _nbL("The set in which a quantity lies shows which results are impossible.",
          "Die Menge, in der eine Größe liegt, zeigt, welche Ergebnisse unmöglich sind.")],
 6: [_nbL("Σ adds up terms, Π multiplies them.",
          "Σ addiert Glieder, Π multipliziert sie."),
     _nbL("Both limits belong to it: from 3 to 7 there are five terms.",
          "Beide Grenzen gehören dazu: Von 3 bis 7 sind es fünf Glieder."),
     _nbL("n! is the product of 1 to n, and 0! = 1.",
          "n! ist das Produkt von 1 bis n, und 0! = 1.")],
 7: [_nbL("The binomial coefficient is the number of selections without regard to order.",
          "Der Binomialkoeffizient ist die Zahl der Auswahlen ohne Beachtung der Reihenfolge."),
     _nbL("It is the ordered number divided by k!.",
          "Er ist die geordnete Anzahl geteilt durch k!."),
     _nbL("Decide first whether a different order is a different result.",
          "Entscheide zuerst, ob eine andere Reihenfolge ein anderes Ergebnis ist.")],
})

notebook_start()
