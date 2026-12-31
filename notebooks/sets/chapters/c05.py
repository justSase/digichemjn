_intro = (
  "Four number sets are used in the course; each contains the previous one and allows further operations" + cite(1) + ". ℕ is used for counting. In ℤ every number has an inverse for addition: 3 + (−3) = 0. In ℚ every number except 0 has an inverse for multiplication: 2 · ½ = 1. ℝ also contains the irrational numbers: "
  + imath(r"\sqrt{2}") + ", e and π are not fractions.")

info = concept_box(_intro,
    r"$\mathbb{N}\subset\mathbb{Z}\subset\mathbb{Q}\subset\mathbb{R}$",
    variables=[("ℕ", "natural numbers {1, 2, 3, …}; ℕ₀ includes 0"),
               ("ℤ", "integers {…, −2, −1, 0, 1, 2, …} — addition has inverses"),
               ("ℚ", "rationals {p/q | p, q ∈ ℤ, q ≠ 0} — every number except 0 has an inverse for multiplication"),
               ("ℝ", "reals — every Cauchy sequence converges; no gaps left")],
    extra_html=(
      "<div style='max-width:800px;margin:14px auto 0;text-align:justify;line-height:1.6'>"
      "All four have an <b>order relation</b>: of two different numbers one is always the smaller. ℤ makes subtraction possible without restriction, ℚ division by every number except 0. ℝ is <b>complete</b>: every Cauchy sequence converges in ℝ. In ℚ this is not the case; a sequence of fractions can approach √2, which is not in ℚ.<br><br><b>Intervals are also sets</b>. The bracket shows whether an endpoint belongs to them:<br>"
      + imath(r"(a,b)=\{x\in\mathbb{R}\mid a<x<b\}") + " open — neither end belongs<br>"
      + imath(r"[a,b)=\{x\in\mathbb{R}\mid a\leq x<b\}") + " half-open<br>"
      + imath(r"(a,b]=\{x\in\mathbb{R}\mid a<x\leq b\}") + " half-open<br>"
      + imath(r"[a,b]=\{x\in\mathbb{R}\mid a\leq x\leq b\}") + " compact — both ends belong<br><br>"
      "Restrictions are written the same way: " + imath(r"\mathbb{R}^+=\{x\in\mathbb{R}\mid x\geq0\}")
      + ". A concentration lives in " + imath(r"\mathbb{R}^+") + " and cannot be negative.</div>"))


def _render_c05(zoom=1.0, kind=0):
    """The number line, and what each set actually occupies on it."""
    kind = int(kind)
    fig, ax = fixed_canvas(figsize=(6.8, 3.3), left=.06, right=.97, top=.94, bottom=.20)
    ax.set_xlim(-4.4, 4.4); ax.set_ylim(-1.15, 1.15)
    ax.set_yticks([]); ax.set_xticks(range(-4, 5))
    theme_axes(ax, grid=False)
    ax.axhline(0, color=PLOT_INK, lw=1.2)
    z = float(zoom)
    if kind == 0:                       # N
        pts = np.arange(1, 5)
        ax.plot(pts, np.zeros_like(pts, dtype=float), "o", color=PAL["sum"], ms=10, zorder=3)
        lab = "ℕ = {1, 2, 3, …}"
    elif kind == 1:                     # Z
        pts = np.arange(-4, 5)
        ax.plot(pts, np.zeros_like(pts, dtype=float), "o", color=PAL["sum"], ms=10, zorder=3)
        lab = "ℤ — with 0 and the negative numbers"
    elif kind == 2:                     # Q, denser as you zoom
        n = int(4 + 34 * z)
        pts = np.unique(np.concatenate([np.arange(-4, 5)] +
                                       [np.arange(-4 * k, 4 * k + 1) / k
                                        for k in range(1, n)]))
        ax.plot(pts, np.zeros_like(pts), "o", color=PAL["sum"], ms=4.5, alpha=.85, zorder=3)
        lab = "ℚ — dense, but not complete"
    else:                               # R
        ax.plot([-4.3, 4.3], [0, 0], "-", color=PAL["sum"], lw=7, alpha=.65,
                solid_capstyle="butt", zorder=2)
        lab = "ℝ — complete"
    # √2 and π are the witnesses: in R, never in Q
    for x, nm in ((np.sqrt(2), "√2"), (np.pi, "π")):
        ax.plot([x], [0], "v", color=PAL["z"], ms=9, zorder=4)
        ax.text(x, 0.16, nm, ha="center", fontsize=10, color=PAL["z"])
    ax.text(0, -0.72, lab, ha="center", fontsize=12, color=PLOT_INK, fontweight="bold")
    return fig


def _read_c05(zoom=1.0, kind=0):
    kind = int(kind)
    rows = [(_nbL("new", "neu"), [_nbL("counting", "Zählen"), _nbL("subtraction", "Subtraktion"), _nbL("division", "Division"), _nbL("completeness", "Vollständigkeit")][kind]),
            ("countable?", "yes" if kind < 3 else "no — uncountable"),
            ("contains √2?", _nbL("yes", "ja") if kind == 3 else _nbL("no", "nein"))]
    return readout(rows[:1], rows[1:])


viz = [viz_intro_box("",
    "Choose one of the four sets. For ℚ, raise the <b>density</b>: more and more fractions are drawn, and the points lie ever closer together. <b>√2 and π are never among them</b>. ℚ is <i>dense</i>, but not <i>complete</i>; ℝ is both.")]
viz += slider_plot(_render_c05,
                   {"kind": IntSlider(value=0, min=0, max=3, step=1, description=_nbL("set", "Menge")),
                    "zoom": FloatSlider(value=1.0, min=0.0, max=1.0, step=0.05,
                                        description=_nbL("density", "Dichte"))},
                   readout_fn=_read_c05, plan="mg5")

_CH = [
  ("−7",              "Z"),
  ("3/4",             "Q"),
  ("√2",              "R"),
  ("0",               "Z"),
  ("π",               "R"),
  ("12",              "N"),
]
_pick_i = int(_rng.integers(0, len(_CH)))
_val, _home = _CH[_pick_i]
_OPTS = ["ℕ — the natural numbers",
         "ℤ but not ℕ — 0 or a negative integer",
         "ℚ but not ℤ — a genuine fraction",
         "ℝ but not ℚ — irrational"]
_WANT = {"N": 0, "Z": 1, "Q": 2, "R": 3}[_home]

practice = [
  exercise_box("", taskline("<b>In which number set is " + imath(_val.replace("√2", r"\sqrt{2}")
               .replace("π", r"\pi")) + "?</b>")
      + "<div>Every one of these numbers is in ℝ. Give the <i>smallest</i> of the four sets that contains it.</div>"),
  choice_answer("", _OPTS, lambda i, lab: _ans_t5(i, lab), task="t5", answer=lambda: _WANT,
                wrong=lambda: [
                  (0, "ℕ holds only the counting numbers 1, 2, 3, … Is yours one of them?"),
                  (1, "Your number is in ℤ, but a smaller set already has it. Start with ℕ." if _WANT < 1 else
                      "ℤ holds whole numbers only. Can you write yours without a fraction and without decimals?"),
                  (2, "Your number is in ℚ, but a smaller set already has it. Is it a whole number?" if _WANT < 2 else
                      "ℚ holds the fractions of two whole numbers. Is there a fraction that gives exactly this number?"),
                  (3, "Your number is in ℝ, but a smaller set already has it. Can you write it as a fraction of two whole numbers?"),
                ]),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t5", lambda: [
    "Go through ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ from left to right and stop at the first set that contains the number. ℕ contains 1, 2, 3, …, ℤ adds zero and the negatives, ℚ adds every fraction p/q, and ℝ adds the numbers that are no fraction at all.",
    "Ask three questions about %s, in this order. Is it a whole number of at least 1? Is it a whole number at all? Can it be written as a fraction of two whole numbers? The first yes tells you the step; if all three are no, it is irrational." % _val,
  ], forbid=lambda: (_OPTS[_WANT],)),
  code_fold("from fractions import Fraction\n\n"
            "def smallest_home(x):\n"
            "    # x: a Fraction or a float\n"
            "    # return 'N', 'Z', 'Q' or 'R'\n"
            "    return ...\n",
            lambda g: _check_t5(g), task="t5", locked_by="t4",
            solution="from fractions import Fraction\n\n"
                     "def smallest_home(x):\n"
                     "    if isinstance(x, Fraction):\n"
                     "        if x.denominator != 1:\n"
                     "            return 'Q'\n"
                     "        return 'N' if x.numerator >= 1 else 'Z'\n"
                     "    # a float that is not a whole number cannot be told from a\n"
                     "    # rational by inspection, so the irrationals come in as floats\n"
                     "    return 'R' if x != int(x) else ('N' if x >= 1 else 'Z')\n"),
]


def _ans_t5(i, lab):
    if i == _WANT:
        why = {"N": "it counts, so ℕ already has it",
               "Z": "ℕ has no negatives and (by the script's convention) no 0",
               "Q": "it is a ratio of integers but not a whole number",
               "R": "it is not a ratio of integers at all"}[_home]
        return True, "Correct — %s." % why
    return False, "Work up from ℕ and stop at the first set that already contains it."


def _check_t5(g):
    f = g.get("smallest_home")
    if not callable(f):
        return False, "Define a function called smallest_home(x)."
    from fractions import Fraction as _F
    cases = [(_F(12), "N"), (_F(-7), "Z"), (_F(0), "Z"), (_F(3, 4), "Q"),
             (float(np.sqrt(2)), "R"), (float(np.pi), "R")]
    for x, want in cases:
        try:
            got = f(x)
        except Exception as e:
            return False, "smallest_home(%r) raised %r." % (x, e)
        if got is None:
            return False, "For %r your function returns nothing. Every branch needs a return." % (x,)
        if got is ...:
            return False, _shape(got, "letter")
        got = str(got).strip().upper()
        if got not in ("N", "Z", "Q", "R"):
            return False, "Return one of the four letters 'N', 'Z', 'Q' or 'R', not %r." % (got,)
        if got == want:
            continue
        if x == 0:
            return False, "0 is not a counting number here: ℕ starts at 1 in this notebook."
        if want == "Z" and got == "N":
            return False, "Your function puts a negative number into ℕ. Check the sign as well, not only whether it is whole."
        if want == "Q" and got in ("N", "Z"):
            return False, "Your function takes a fraction for a whole number. Look at the denominator."
        if want == "Q":
            return False, "3/4 is a fraction of two whole numbers, so a smaller set than ℝ already has it."
        if want == "R":
            return False, "Your function takes an irrational number for a rational one. Here the irrational numbers come in as float, the others as Fraction."
        return False, "Your function chooses too large a set for %r. Start with the smallest and stop at the first that fits." % (x,)
    return True, "Correct on all six, including 0 and the two irrationals."


interp = interpretation_box(
  "The set in which a quantity lies is part of the model and allows a simple check. A particle number is in ℕ; a fitted value of 3.4 therefore cannot be a particle number. A concentration is in " + imath(r"\mathbb{R}^+") + ", so a negative result points to an error. The bracket of an interval states whether an endpoint can be reached or only approached.")

build_chapter(5, "ℕ, ℤ, ℚ, ℝ — and intervals", figure="The number sets on the line",
              info=info, viz=viz, practice=practice, interp=interp, locked_by="t4", task="t5")
