_intro = (
  "The <b>cardinality</b> #A is the number of elements of A — finite or ∞" + cite(1) + ". The number of elements of pairs is given by the <b>Cartesian product</b> " + imath(r"M_1\times M_2")
  + ": the set of all <b>ordered pairs</b> with one entry from each set. Examples are two dice, a die and a coin, or a position and a time.")

info = concept_box(_intro,
    [r"$M = M_1\times M_2 = \{(a,b)\mid a\in M_1 \wedge b\in M_2\}$",
    r"$\# M = \# M_1\cdot \# M_2$"],
    variables=[("#A", "cardinality — the number of elements of A (also written |A|)"),
               ("M₁ × M₂", "the set of all ordered pairs (a, b)"),
               ("Mⁿ", "the product of n identical copies, M × M × … × M"),
               ("#M", "for finite sets: the product m₁ · m₂ · … · mₙ")],
    extra_html=(
      "<div style='max-width:800px;margin:14px auto 0;text-align:justify;line-height:1.6'>"
      "The pairs are <b>ordered</b>. (heads, 3) and (3, heads) are different elements "
      "of different products, and inside " + imath(r"M\times M") + " the pairs (2,5) and (5,2) "
      "are two different elements. In a set, by contrast, the order has no meaning; chapter 7 comes back to this.<br><br>The numbers of elements multiply: every one of the "
      + imath(r"\# M_1") + " first entries can be followed by any of the " + imath(r"\# M_2")
      + " second ones, and none of those combinations coincide.</div>"))


def _render_c03(m1=6, m2=2):
    """The product as a grid — the picture that makes m1·m2 obvious."""
    m1, m2 = int(m1), int(m2)
    fig, ax = fixed_canvas(figsize=(6.6, 3.9), left=.11, right=.97, top=.93, bottom=.15)
    ax.set_xlim(-0.6, 8.6); ax.set_ylim(-0.6, 4.6)
    ax.set_xticks(range(0, 9)); ax.set_yticks(range(0, 5))
    ax.set_xticklabels([str(i + 1) for i in range(9)])
    ax.set_yticklabels([str(i + 1) for i in range(5)])
    theme_axes(ax, grid=True)
    xs, ys = np.meshgrid(np.arange(m1), np.arange(m2))
    ax.plot(xs.ravel(), ys.ravel(), "o", color=PAL["sum"], ms=9, zorder=3)
    # the two factors drawn along their axes
    ax.plot(np.arange(m1), np.full(m1, -0.38), "s", color=PAL["z2"], ms=7, zorder=3)
    ax.plot(np.full(m2, -0.42), np.arange(m2), "s", color=PAL["z"], ms=7, zorder=3)
    ax.set_xlabel("M₁", color=PAL["z2"], fontsize=11)
    ax.set_ylabel("M₂", color=PAL["z"], fontsize=11)
    return fig


def _read_c03(m1=6, m2=2):
    m1, m2 = int(m1), int(m2)
    return readout([("#(M₁ × M₂)", "%d · %d = %d" % (m1, m2, m1 * m2)),
                    ("#(M₁ × M₁)", "%d² = %d" % (m1, m1 * m1))])


viz = [viz_intro_box("",
    "Each dot is one <b>pair</b>, and the grid is the Cartesian product. The squares along the axes are the elements of M₁ and M₂. One further element in M₁ adds a whole column to the grid, that is #M₂ further pairs.")]
viz += slider_plot(_render_c03,
                   {"m1": IntSlider(value=6, min=1, max=9, step=1, description="#M₁"),
                    "m2": IntSlider(value=2, min=1, max=5, step=1, description="#M₂")},
                   readout_fn=_read_c03, plan="mg3")

_d, _c = TV["dice"], TV["coin"]

practice = [
  exercise_box("", taskline("<b>You roll a die with " + str(_d) + " faces and, independently, "
               "spin a marker with " + str(_c) + " sides.</b>")
      + "<div>The set of outcomes is the Cartesian product " + imath(r"M = M_1 \times M_2")
      + _nbL(" with ", " mit ") + imath(r"\# M_1 = %d" % _d) + _nbL(" and ", " und ") + imath(r"\# M_2 = %d" % _c) + ".</div>"
      + "<div style='margin-top:8px'>Give <b>#M</b>, and then <b>#(M₁ × M₁)</b> — the outcomes "
        "of rolling that same die <i>twice</i>, where (2,5) and (5,2) count separately.</div>"),
  numeric_answer([("prod", "#M ="), ("sq", "#(M₁ × M₁) =")],
                 lambda v: _ans_t3(v), task="t3",
                 answer=lambda: {"prod": _d * _c, "sq": _d * _d},
                 wrong=lambda: [
                   ("prod", _d + _c, "You added. Every face of the die can be paired with every side of the marker, so the counts multiply."),
                   ("prod", _d ** _c, "You raised to a power. That would be the die rolled several times. Here one die meets one marker."),
                   ("prod", _d * _d, "That is the die with itself. For #M the second place is the marker."),
                   ("sq", _d * (_d + 1) // 2, "You ignored the order. A pair is ordered: (2,5) and (5,2) are two different pairs."),
                   ("sq", _d * (_d - 1), "The doubles are missing. Nothing forbids rolling the same face twice, so (2,2) counts as well."),
                   ("sq", 2 * _d, "You added the two rolls. Every first roll can be followed by every second roll, so the counts multiply."),
                   ("sq", _d * _c, "That is the die with the marker. Here the same die stands in both places."),
                 ]),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t3", lambda: [
    "Each outcome is a pair: first the die, then the marker. For every face of the die there is a full set of marker results, so the counts multiply. Rolling the same die twice works the same way, with the die in both places.",
    "The die has %d faces and the marker %d sides. #M is the number of faces times the number of sides; for M₁ × M₁ multiply the number of faces by itself." % (_d, _c),
  ], forbid=lambda: (_d * _c, _d * _d)),
  code_fold("import itertools\n\n"
            "def product_size(m1, m2):\n"
            "    # pairs of m1 with m2,\n"
            "    # pairs of m1 with m1\n"
            "    return (..., ...)\n",
            lambda g: _check_t3(g), task="t3", locked_by="t2",
            solution="import itertools\n\n"
                     "def product_size(m1, m2):\n"
                     "    # built out, to show the pairs really are what is counted\n"
                     "    mixed = list(itertools.product(range(m1), range(m2)))\n"
                     "    same  = list(itertools.product(range(m1), repeat=2))\n"
                     "    return (len(mixed), len(same))\n"),
]


def _ans_t3(v):
    w1, w2 = _d * _c, _d * _d
    if abs(v["prod"] - w1) > tol():
        return False, "#M = #M₁ · #M₂ — multiply the two counts."
    if abs(v["sq"] - w2) > tol():
        return False, "Rolling the same die twice gives #M₁ · #M₁ pairs."
    return True, ("Correct: %d · %d = %d, and %d² = %d." % (_d, _c, w1, _d, w2))


def _check_t3(g):
    f = g.get("product_size")
    if not callable(f):
        return False, "Define a function called product_size(m1, m2)."
    for a, b in ((4, 5), (1, 1), (6, 2), (_d, _c)):
        try:
            out = f(a, b)
        except Exception as e:
            return False, "product_size(%d, %d) raised %r." % (a, b, e)
        bad = _shape(out, ("pairs from m1 and m2", "pairs from m1 with itself"))
        if bad:
            return False, bad
        x, y = _whole(out[0]), _whole(out[1])
        if (x, y) == (a * b, a * a):
            continue
        if (x, y) == (a * a, a * b):
            return False, "The two values are in the wrong order: first m1 with m2, then m1 with itself."
        if x != a * b:
            if x == a + b:
                return False, "You add m1 and m2. Every element of the first set can be paired with every element of the second, so the counts multiply."
            return False, "The first value is not right for m1=%d, m2=%d. Draw the pairs as a grid and count the fields." % (a, b)
        if y == a * b:
            return False, "Your second value still uses m2. There m1 is paired with itself."
        if y == a * (a - 1):
            return False, "The pairs of equal elements are missing, such as (2,2). An element may be paired with itself."
        if y == a * (a + 1) // 2:
            return False, "You ignore the order. (2,5) and (5,2) are two different pairs."
        if y == 2 * a:
            return False, "You double m1. Every element is paired with every element, so m1 is multiplied by itself."
        return False, "The second value is not right for m1=%d. Draw the pairs of m1 with itself as a grid and count the fields." % a
    return True, "Correct, including the one-element case."


interp = interpretation_box(
  "The number of combinations grows exponentially with the number of factors. A peptide of length 5 built from the 20 amino acids is an element of " + imath("20^5")
  + " = 3 200 000 possibilities" + cite(4) + ", and length 10 gives " + imath("20^{10}")
  + " ≈ 10¹³. So many sequences cannot be tested one by one. Methods that search a sequence or parameter space therefore examine only a selection.")

build_chapter(3, "Counting: cardinality and the Cartesian product", figure="The grid of pairs",
              info=info, viz=viz, practice=practice, interp=interp, locked_by="t2", task="t3")
