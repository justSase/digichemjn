# R5 (22.11.2026): every answer of Sets is a whole number (a count): "> tol()" — the absolute band of the level, the same
# the reading window uses (py_e38_p2 D4) — instead of "> tol() * max(1, want)" (Gentle accepted 63 for 2⁶ = 64 subsets).
_intro = (
  "A <b>set</b> is a collection of elements" + cite(1) + ". The definition does not specify what the elements are: the six faces of a die, "
  "the twenty natural amino acids, the names of everyone in a city and the real numbers are sets, and the rules in this notebook hold for all of them. For every object it is determined <b>whether it is an element of the set or not</b>.")

# Runde 12 (12.12.2026, Sase): die Wörter in der Formel je Sprache (die Formel ist ein Bild aus dem Bau, je Sprache ein Lauf)
info = concept_box(_intro, [_nbL(r"$M = \{\,\text{the elements of } M\,\}$", r"$M = \{\,\text{die Elemente von } M\,\}$"),
                            _nbL(r"$x \in M \;\text{ or }\; x \notin M$", r"$x \in M \;\text{ oder }\; x \notin M$")],
    variables=[("M", "a set"),
               ("x ∈ M", "x is an element (a member) of M"),
               ("x ∉ M", "x is not an element of M"),
               ("∅", "the empty set: the set without elements")],
    extra_html=(
      "<div style='max-width:800px;margin:14px auto 0;text-align:justify;line-height:1.6'>"
      "A set is finite, countably infinite or uncountable:<br><br>"
      "<b>Finite</b>: the number of elements is a natural number or 0. Example: the faces of a die, "
      + imath(r"M=\{1,2,3,4,5,6\}") + ".<br>"
      "<b>Countably infinite</b>: the elements can be numbered so that each one has a place in the list. Example: the natural numbers, "
      + imath(r"\mathbb{N}=\{1,2,3,4,\dots\}") + ".<br>"
      "<b>Uncountable</b>: no such list exists. Example: the real numbers "
      + imath(r"\mathbb{R}") + ".<br><br>"
      "Between any two different real numbers there are uncountably many real numbers.</div>"))


def _render_c01(n=6):
    """A set as a bag of dots: the picture that says 'membership, nothing else'."""
    fig, ax = fixed_canvas(figsize=(6.4, 3.6), left=.04, right=.98, top=.95, bottom=.06)
    ax.set_xlim(-1.35, 1.35); ax.set_ylim(-0.85, 0.85)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    for sp in ax.spines.values():
        sp.set_visible(False)
    th = np.linspace(0, 2 * np.pi, 220)
    ax.plot(0.95 * np.cos(th) - 0.15, 0.62 * np.sin(th), color=PAL["z2"], lw=2.0)
    n = int(n)
    # elements inside, on a ring so they never collide however many there are
    ang = np.linspace(0.2, 2 * np.pi + 0.2, n, endpoint=False)
    rr = 0.44 if n > 3 else 0.0
    ax.plot(rr * np.cos(ang) - 0.15, 0.30 * np.sin(ang), "o",
            color=PAL["sum"], ms=11, zorder=3)
    for i, (x, y) in enumerate(zip(rr * np.cos(ang) - 0.15, 0.30 * np.sin(ang))):
        ax.text(x, y, str(i + 1), ha="center", va="center", fontsize=8,
                color="white", zorder=4, fontweight="bold")
    # one element that is NOT in the set
    ax.plot([1.08], [0.42], "o", color=PAL["z"], ms=11, zorder=3)
    ax.text(1.08, 0.42, "x", ha="center", va="center", fontsize=8,
            color="white", zorder=4, fontweight="bold")
    ax.text(1.08, 0.62, "x ∉ M", ha="center", va="bottom", fontsize=10, color=PLOT_INK)
    ax.text(-0.15, 0.66, "M", ha="center", va="bottom", fontsize=13, color=PAL["z2"],
            fontweight="bold")
    return fig


def _read_c01(n=6):
    n = int(n)
    return readout([(_nbL("kind", "Art"), _nbL("finite", "endlich")), ("is x in M?", "no — x ∉ M")],
                   [("subsets of M", str(2 ** n))])


viz = [viz_intro_box("",
    "The line encloses the set M: the dots inside are its elements, the red dot x is not an element. The order and the position of the dots have no meaning. Change the number of elements: each further element doubles the number of subsets.")]
viz += slider_plot(_render_c01,
                   {"n": IntSlider(value=6, min=1, max=12, step=1, description="# M")},
                   readout_fn=_read_c01, plan="mg1")

_A = TV["A"]
practice = [
  exercise_box("", taskline("<b>Your personal set is A = " + setstr(_A) + ".</b>")
      + "<div>Answer two questions about it. <b>How many elements</b> does A have — that is "
        "written <b>#A</b> (some books write |A|). And <b>how many different subsets</b> does A "
        "have, counting the empty set ∅ and A itself?</div>"
      + "<div style='margin-top:10px'>A subset is determined by deciding for each element independently whether it belongs to the subset.</div>"),
  numeric_answer([("card", "#A ="), ("subs", "number of subsets =")],
                 lambda v: _ans_t1(v), task="t1",
                 answer=lambda: {"card": len(_A), "subs": 2 ** len(_A)},   # R5: reading window
                 wrong=lambda: [
                   ("card", sum(_A), "You added the elements up. #A asks how many elements there are, not for their sum."),
                   ("card", max(_A), "That is the largest element of A. #A asks how many elements there are."),
                   ("card", len(_A) + 1, "One too many. Tick off each element in the list. ∅ is a subset of A, not an element of A."),
                   ("card", len(_A) - 1, "One too few. Tick off each element in the list, the first and the last one too."),
                   ("subs", 2 ** len(_A) - 1, "One is missing: the empty set ∅ and A itself are both subsets of A."),
                   ("subs", 2 ** len(_A) - 2, "Two are missing: the empty set ∅ and A itself are both subsets of A."),
                   ("subs", 2 * len(_A), "You doubled the number of elements. But every single element doubles the number of subsets, so the twos multiply."),
                   ("subs", len(_A) ** 2, "You squared the number of elements. Each element has two choices, in or out: it is the 2 that is multiplied, once per element."),
                   ("subs", len(_A), "That is the number of elements. For a subset you decide for each of them: in or out."),
                 ]),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t1", [
    "Count each element of A once: a set has no repeats. For the subsets, go through the elements one at a time and decide for each: in or out. The decisions are independent, so the numbers of choices multiply.",
    "Count the elements in the list above, each one once. With n elements there are n decisions with two choices each: 2 · 2 · … · 2, with n factors. Check the rule on a small set: {a, b} has the subsets ∅, {a}, {b} and {a, b}.",
  ], forbid=lambda: (len(_A), 2 ** len(_A))),
  code_fold("def about(A):\n"
            "    # first: number of elements\n"
            "    # second: number of subsets\n"
            "    n = ...\n"
            "    return (..., ...)\n",
            lambda g: _check_t1(g), task="t1",
            solution="def about(A):\n"
                     "    n = len(set(A))     # a set has no repeats\n"
                     "    return (n, 2 ** n)  # two choices, in or out, per element\n"),
]


def _ans_t1(v):
    n = len(_A)
    if abs(v["card"] - n) > tol():
        return False, ("#A is the number of elements you can count in " + setstr(_A) + ".")
    if abs(v["subs"] - 2.0 ** n) > tol():
        return False, "Each element is independently in or out, so the count is a power of two."
    return True, "Correct: #A = %d and 2^%d = %d subsets." % (n, n, 2 ** n)


def _check_t1(g):
    f = g.get("about")
    if not callable(f):
        return False, "Define a function called about(A) that returns a tuple."
    for trial in ([1, 2, 3], [5, 5, 7], [], _A):
        try:
            out = f(list(trial))
        except Exception as e:
            return False, "about(%r) raised %r." % (trial, e)
        bad = _shape(out, ("number of elements", "number of subsets"))
        if bad:
            return False, bad
        n, a, b = len(set(trial)), _whole(out[0]), _whole(out[1])
        if a == 2 ** n and b == n and a != n:
            return False, "The two values are in the wrong order: first the elements, then the subsets."
        if a != n:
            if a == len(trial):
                return False, "In [5, 5, 7] the 5 stands twice, but a set has every element only once. Count the different elements."
            if a == sum(trial):
                return False, "You add the elements up. The question is how many there are."
            return False, "For %r your function counts %r elements. Count them by hand and compare." % (trial, a)
        if b != 2 ** n:
            if b == 2 ** len(trial):
                return False, "For the subsets you still use the length of the list. In [5, 5, 7] the 5 stands twice, a set has it only once."
            if b == 2 ** n - 1:
                return False, "One subset is missing: the empty set ∅ counts, and so does A itself."
            if b == n ** 2:
                return False, "You square the number of elements. Each element has two choices, in or out: it is the 2 that is multiplied. In Python 2 ** 3 is 2 · 2 · 2."
            if b == 2 * n:
                return False, "You double the number of elements. But every single element doubles the number of subsets."
            return False, "For %r your function gives %r subsets. Write them all down for a small list and compare." % (trial, b)
    return True, "Correct, including the repeated element and the empty list."


interp = interpretation_box(
  "All rules in this notebook use only the relation <b>element or not element</b>. They therefore hold in the same way for faces of a die, amino acids and real numbers. A set with n elements has 2ⁿ subsets: for the twenty amino acids these are 2²⁰ ≈ a million. Such numbers are calculated, not listed.")

build_chapter(1, "What a set is", figure="A set and its elements", info=info, viz=viz, practice=practice, interp=interp,
              task="t1", chapter_open=True)
