_intro = (
  "The set operations obey rules similar to those of arithmetic, and also the rules of De Morgan" + cite(1) + ". ∩ and ∪ are both <b>commutative</b> and <b>associative</b>, like + and ·. "
  "They are also <b>distributive</b> — but unlike arithmetic, in <i>both</i> directions. The rules of <b>De Morgan</b> state: a complement turns ∪ into ∩ and back.")

info = concept_box(_intro,
    [r"$(A\cup B)^C = A^C \cap B^C$", r"$(A\cap B)^C = A^C \cup B^C$"],
    variables=[(_nbL("commutative", "kommutativ"), "A ∪ B = B ∪ A,  A ∩ B = B ∩ A"),
               (_nbL("associative", "assoziativ"), "(A ∪ B) ∪ C = A ∪ (B ∪ C)"),
               (_nbL("distributive", "distributiv"), "A ∪ (B ∩ C) = (A ∪ B) ∩ (A ∪ C)"),
               ("De Morgan", "a complement swaps ∪ and ∩")],
    extra_html=(
      "<div style='max-width:800px;margin:14px auto 0;text-align:justify;line-height:1.6'>"
      "In words: <i>not (in A or in B)</i> means <i>not in A and not in B</i>. When the complement is applied to each set, ∪ must therefore be replaced by ∩.<br><br>Further rules: " + imath(r"A\cap M = A") + ", "
      + imath(r"A\cup\emptyset = A") + ", " + imath(r"A\cup A^C = M") + _nbL(" and ", " und ")
      + imath(r"A\cap A^C = \emptyset") + ".<br><br>These rules can be proved with logic: "
      + imath(r"A\cap B=\{x\mid x\in A \wedge x\in B\}") + ". The rules for sets correspond to the rules for <b>and</b> and <b>or</b> in logic.</div>"))


def _render_c04(which=0, step=0):
    """De Morgan, left side against right side, filled the same way."""
    import matplotlib.patches as mpatches
    which, step = int(which), int(step)
    fig, ax = fixed_canvas(figsize=(6.8, 3.7), left=.02, right=.99, top=.99, bottom=.02)
    ax.set_xlim(-1.95, 1.95); ax.set_ylim(-1.1, 1.1)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    for sp in ax.spines.values():
        sp.set_visible(False)
    r, d = 0.70, 0.46
    A, B = (-d, 0.0), (d, 0.0)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.add_patch(mpatches.Rectangle((-1.88, -1.02), 3.76, 2.04, fill=False,
                                    ec=PLOT_INK, lw=1.2, ls=(0, (5, 4))))
    ax.text(-1.66, 0.80, "M", ha="center", va="center", fontsize=12, color=PLOT_INK, fontweight="bold")
    fillc = PAL["sum"]
    cA = mpatches.Circle(A, r, transform=ax.transData)
    cB = mpatches.Circle(B, r, transform=ax.transData)
    if which == 0:      # (A ∪ B)ᶜ  built in two steps
        if step == 0:                       # A ∪ B
            for c in (A, B):
                ax.add_patch(mpatches.Circle(c, r, color=PAL["aux"], alpha=.45, lw=0))
        else:                               # its complement
            ax.add_patch(mpatches.Rectangle((-1.88, -1.02), 3.76, 2.04,
                                            color=fillc, alpha=.38, lw=0))
            for c in (A, B):
                ax.add_patch(mpatches.Circle(c, r, color="white", alpha=1.0, lw=0, zorder=2))
    else:               # Aᶜ ∩ Bᶜ  built in two steps
        if step == 0:                       # Aᶜ
            ax.add_patch(mpatches.Rectangle((-1.88, -1.02), 3.76, 2.04,
                                            color=PAL["aux"], alpha=.38, lw=0))
            ax.add_patch(mpatches.Circle(A, r, color="white", alpha=1.0, lw=0, zorder=2))
        else:                               # Aᶜ ∩ Bᶜ
            ax.add_patch(mpatches.Rectangle((-1.88, -1.02), 3.76, 2.04,
                                            color=fillc, alpha=.38, lw=0))
            for c in (A, B):
                ax.add_patch(mpatches.Circle(c, r, color="white", alpha=1.0, lw=0, zorder=2))
    ax.plot(A[0] + r * np.cos(th), r * np.sin(th), color=PAL["z2"], lw=2.0, zorder=3)
    ax.plot(B[0] + r * np.cos(th), r * np.sin(th), color=PAL["z"], lw=2.0, zorder=3)
    ax.text(A[0] - 0.35, 0.34, "A", ha="center", va="center", fontsize=13, color=PAL["z2"], fontweight="bold", zorder=4)
    ax.text(B[0] + 0.35, 0.34, "B", ha="center", va="center", fontsize=13, color=PAL["z"], fontweight="bold", zorder=4)
    return fig


_SIDE = [["A ∪ B", "(A ∪ B)ᶜ"], ["Aᶜ", "Aᶜ ∩ Bᶜ"]]


def _read_c04(which=0, step=0):
    which, step = int(which), int(step)
    same = "yes — the same region" if step == 1 else "not yet"
    return readout([(_nbL("showing", "zeigt"), _SIDE[which][step]),
                    ("result", "(A ∪ B)ᶜ" if which == 0 else "Aᶜ ∩ Bᶜ")],
                   [("sets equal?", same)])


viz = [viz_intro_box("",
    "The rule of De Morgan in two steps per side. Set <b>side</b> to the left and step through: first "
    + imath(r"A\cup B") + ", then everything outside it. Now switch to the right side and step "
    "through " + imath("A^C") + " and then " + imath(r"A^C\cap B^C") + ". At step 1 both sides "
    "fill <b>exactly the same region</b>: the two sets are equal.")]
viz += slider_plot(_render_c04,
                   {"which": IntSlider(value=0, min=0, max=1, step=1, description=_nbL("side", "Seite")),
                    "step": IntSlider(value=0, min=0, max=1, step=1, description=_nbL("step", "Schritt"))},
                   readout_fn=_read_c04, plan="mg4")

_A, _B, _M = TV["A"], TV["B"], TV["M"]
_lhs = sorted(set(_M) - (set(_A) | set(_B)))
_wrong = sorted(set(_M) - (set(_A) & set(_B)))

practice = [
  exercise_box("", taskline("<b>With M = " + setstr(_M) + ", A = " + setstr(_A)
               + " and B = " + setstr(_B) + ", how many elements are in "
               + imath(r"(A\cup B)^C") + "?</b>")
      + "<div>There are two ways to the result. Build "
        + imath(r"A\cup B") + " and count what is left over in M, or build "
        + imath("A^C") + _nbL(" and ", " und ") + imath("B^C") + " separately and intersect them. Both must "
        "give the same number.</div>"
      + "<div style='margin-top:10px'>Then answer the second question: is "
        + imath(r"(A\cap B)^C") + " the same set? Enter <b>1</b> for yes, <b>0</b> for no.</div>"),
  numeric_answer([("n", "#(A ∪ B)ᶜ ="), ("same", "is (A ∩ B)ᶜ the same set? 1 / 0 =")],
                 lambda v: _ans_t4(v), task="t4",
                 answer=lambda: {"n": len(_lhs), "same": (1.0 if set(_lhs) == set(_wrong) else 0.0, 0.4)},
                 wrong=lambda: [
                   ("n", len(_wrong), "That is (A ∩ B)ᶜ, everything except the shared elements. For (A ∪ B)ᶜ an element has to be outside both sets."),
                   ("n", len(set(_A) | set(_B)), "That is A ∪ B itself. The small ᶜ asks for the rest: what is left over in M."),
                   ("n", len(set(_A) & set(_B)), "That is A ∩ B. Build A ∪ B first, then take what is left over in M."),
                   ("n", len(_M) - len(_A) - len(_B), "You took #A and #B off #M. The shared elements were taken off twice that way."),
                   ("same", 1, "Take an element that is only in A. Is it in (A ∩ B)ᶜ? Is it in (A ∪ B)ᶜ?"),
                 ]),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t4", lambda: [
    "Take the complement last: first build A ∪ B, then keep the elements of M that are not in it. De Morgan says the same set comes out as Aᶜ ∩ Bᶜ, the elements that are in neither set.",
    "M has %d elements. Strike out every element that is in A or in B, and count what is left. For the second question build (A ∩ B)ᶜ, everything except the shared elements, and compare it with the first set element by element." % len(set(_M)),
  ], forbid=lambda: (len(_lhs),)),
  code_fold("def de_morgan(M, A, B):\n"
            "    # first: how many lie\n    # neither in A nor in B?\n"
            "    # then True or False:\n"
            "    # is (A and B)^C the same?\n"
            "    return (..., ...)\n",
            lambda g: _check_t4(g), task="t4", locked_by="t3",
            solution="def de_morgan(M, A, B):\n"
                     "    M, A, B = set(M), set(A), set(B)\n"
                     "    left  = M - (A | B)          # (A u B)^C\n"
                     "    other = M - (A & B)          # (A n B)^C = A^C u B^C\n"
                     "    return (len(left), left == other)\n"),
]


def _ans_t4(v):
    want = len(_lhs)
    if abs(v["n"] - want) > tol():
        return False, ("Count the elements of M that are in neither A nor B. There are %d "
                       "elements in M altogether." % len(_M))
    same = (set(_lhs) == set(_wrong))
    if abs(v["same"] - (1.0 if same else 0.0)) > 0.4:
        return False, ("Compare the two sets element by element — De Morgan says (A ∩ B)ᶜ is "
                       "Aᶜ ∪ Bᶜ, which is a <i>larger</i> region whenever A ∩ B ≠ ∅.")
    return True, ("Correct: #(A ∪ B)ᶜ = %d, and the two complements %s."
                  % (want, "do coincide here" if same else "are different sets"))


def _check_t4(g):
    f = g.get("de_morgan")
    if not callable(f):
        return False, "Define a function called de_morgan(M, A, B)."
    trials = [(range(1, 10), [1, 2], [2, 3]), (range(1, 5), [1], [1]),
              (range(1, 6), [1, 2], [3, 4]), (_M, _A, _B)]
    for M, A, B in trials:
        try:
            out = f(list(M), list(A), list(B))
        except Exception as e:
            return False, "de_morgan raised %r." % (e,)
        bad = _shape(out, ("#(A ∪ B)ᶜ", "True or False"), 1)
        if bad:
            return False, bad
        out = (_whole(out[0]), out[1])
        sM, sA, sB = set(M), set(A), set(B)
        left, other = sM - (sA | sB), sM - (sA & sB)
        if out[0] != len(left):
            if out[0] == len(other):
                return False, "Your first value is #(A ∩ B)ᶜ. An element of (A ∪ B)ᶜ is outside A and outside B."
            if out[0] == len(sA | sB):
                return False, "Your first value is #(A ∪ B). The complement is still missing: what is left over in M?"
            if out[0] == len(sM) - len(sA) - len(sB):
                return False, "You take #A and #B off #M. Shared elements are taken off twice that way. Build A ∪ B first."
            return False, "The first value is not right for M=%r, A=%r, B=%r. Strike out every element of A and of B and count the rest." % (list(M), A, B)
        if not isinstance(out[1], (bool, np.bool_, int)):
            return False, "The second value answers a yes-or-no question. Return True or False, for example with ==."
        if bool(out[1]) != (left == other):
            if left == other:
                return False, "For A=%r and B=%r the two complements are the same set. Let Python compare them with == instead of a fixed answer." % (A, B)
            return False, "For A=%r and B=%r the two complements differ. Build both sets and compare the sets themselves, not a fixed answer." % (A, B)
    return True, "Correct, including the disjoint case and A = B."


interp = interpretation_box(
  "The rule of De Morgan applies whenever a condition is negated, for example when data are selected. A filter excludes all samples that are contaminated <b>or</b> unlabelled. It then keeps exactly the samples that are not contaminated <b>and</b> labelled: the negation turns <i>or</i> into <i>and</i>.")

build_chapter(4, "The rules, and De Morgan", figure="De Morgan in the picture",
              info=info, viz=viz, practice=practice, interp=interp, locked_by="t3", task="t4")
