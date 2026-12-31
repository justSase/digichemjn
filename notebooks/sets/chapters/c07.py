_intro = (
  "The binomial coefficient answers one question: <b>in how many ways can k elements be chosen from n if the order has no meaning?</b>" + cite(1) + " It is used in statistics, for example in the binomial distribution.")

info = concept_box(_intro,
    [r"$\binom{n}{k}=\frac{n!}{(n-k)!\,k!}$", r"$(a+b)^n=\sum_{j=0}^{n}\binom{n}{j}a^j b^{n-j}$"],
    variables=[("n", "how many there are to choose from"),
               ("k", "how many are chosen"),
               ("n!/(n−k)!", "the ordered count — n · (n−1) · … · (n−k+1)"),
               ("k!", "the number of orders of the k chosen items; one divides by it")],
    extra_html=(
      "<div style='max-width:800px;margin:14px auto 0;text-align:justify;line-height:1.6'>"
      "The lecture script uses the lottery as an example. Six numbers from 49: there are 49 "
      "choices for the first, 48 for the second, and so on down to 44 — "
      + imath(r"49\cdot48\cdot47\cdot46\cdot45\cdot44") + ". On a lottery ticket, however, the order has no meaning, and the same six numbers can be arranged in "
      + imath("6! = 720") + " orders. The number is therefore divided by it:<br><br>"
      + imath(r"\binom{49}{6}=\frac{49\cdot48\cdot47\cdot46\cdot45\cdot44}{6\cdot5\cdot4\cdot3\cdot2\cdot1}=13\,983\,816")
      + "<br><br>The Cartesian product in chapter 3 contains ordered pairs. In a selection the order has no meaning; therefore one divides by the number k! of orders.<br><br>The second formula contains the same coefficient. Expanding "
      + imath("(a+b)^n") + " means picking, from each of the n brackets, either a or b; the "
      "term " + imath("a^j b^{n-j}") + " appears exactly as often as there are ways of choosing "
      "which j brackets contributed the a — which is " + imath(r"\binom{n}{j}") + ".</div>"))


def _render_c07(n=6, k=3):
    """Pascal's triangle: the coefficients, with the chosen one marked."""
    from math import comb
    n, k = int(n), int(k)
    k = min(k, n)
    fig, ax = fixed_canvas(figsize=(6.8, 4.1), left=.03, right=.99, top=.97, bottom=.03)
    N = 8          # n2: up to 8 the numbers stand clear of each other on the phone too
    ax.set_xlim(-0.7, N + 0.2); ax.set_ylim(-0.7, N + 0.2)
    ax.set_xticks([]); ax.set_yticks([]); ax.invert_yaxis()
    for sp in ax.spines.values():
        sp.set_visible(False)
    for r in range(N + 1):
        for c in range(r + 1):
            x = c - r / 2.0 + N / 2.0
            y = r
            v = comb(r, c)
            on = (r == n and c == k)
            row = (r == n)
            ax.text(x, y, str(v), ha="center", va="center",
                    fontsize=9.5 if not on else 11.5,
                    color=("white" if on else (PLOT_INK if not row else PAL["z2"])),
                    fontweight=("bold" if on or row else "normal"),
                    zorder=4,
                    bbox=(dict(boxstyle="circle,pad=0.28", fc=PAL["sum"], ec="none")
                          if on else None))
    return fig


def _read_c07(n=6, k=3):
    from math import comb, factorial
    n, k = int(n), int(k)
    k = min(k, n)
    return readout([("ordered count", "%d!/(%d−%d)! = %d"
                     % (n, n, k, factorial(n) // factorial(n - k))),
                    ("orders of the k elements", "%d! = %d" % (k, factorial(k)))],
                   [("n choose k", "C(%d, %d) = %d" % (n, k, comb(n, k)))])


viz = [viz_intro_box("",
    "Every number here is a binomial coefficient, and the row you pick is the row of "
    + imath("(a+b)^n") + ". The triangle is <b>symmetric</b>: choosing k items is the same as leaving out n−k items. Each entry is the sum of the two above it (Pascal's rule), because a given element either belongs to the selection or does not.")]
viz += slider_plot(_render_c07,
                   {"n": IntSlider(value=6, min=0, max=8, step=1, description="n"),
                    "k": IntSlider(value=3, min=0, max=8, step=1, description="k")},
                   readout_fn=_read_c07, plan="mg7")

_n, _k = TV["n_ch"], TV["k_ch"]
from math import comb as _comb, factorial as _fact
_want_ch = _comb(_n, _k)
_want_ord = _fact(_n) // _fact(_n - _k)

practice = [
  exercise_box("", taskline("<b>You choose " + str(_k) + " items out of " + str(_n)
               + ".</b>")
      + "<div>Give two numbers. First the <b>ordered</b> count, in which a different order counts as a different selection: " + imath(r"%d\cdot%d\cdot\ldots" % (_n, _n - 1))
      + ", with " + str(_k) + " factors. Then the <b>unordered</b> count "
      + imath(r"\binom{%d}{%d}" % (_n, _k)) + ", where only the set of chosen items "
        "matters.</div>"
      + "<div style='margin-top:10px'>The second is the first divided by " + str(_k)
      + "!. Check your two numbers with this ratio.</div>"),
  numeric_answer([("ordered", "ordered ="), ("choose", "C(%d, %d) =" % (_n, _k))],
                 lambda v: _ans_t7(v), task="t7",
                 answer=lambda: {"ordered": _want_ord, "choose": _want_ch},
                 wrong=lambda: [
                   ("ordered", _n ** _k, "That would allow the same item to be picked twice. Every pick removes one item, so the factors get smaller."),
                   ("ordered", _want_ch, "That is the count without order. Here it matters which item came first."),
                   ("ordered", _n * _k, "You multiplied n by k. There is one factor per pick, and each is one smaller than the one before."),
                   ("ordered", _want_ord * (_n - _k), "One factor too many. There are exactly as many factors as picks."),
                   ("ordered", _want_ord // (_n - _k + 1), "One factor too few. There are exactly as many factors as picks."),
                   ("choose", _want_ord, "That is the ordered count again. Every choice is in there once for each order of its items."),
                   ("choose", _want_ord / _k, "You divided by k. The chosen items can be put in k! different orders, not in k."),
                   ("choose", _want_ord * _fact(_k), "You multiplied by k!. Without order there are fewer ways, not more."),
                 ]),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t7", lambda: [
    "Ordered: for the first pick there are n items, for the second one fewer, and so on, one factor per pick. Unordered: every choice of k items was counted once for each of its k! orders, so divide by k!.",
    "Here n is %d and k is %d. The ordered count is %d · %d · … with %d factors, and C(%d, %d) is that product divided by %d!." % (_n, _k, _n, _n - 1, _k, _n, _k, _k),
  ], forbid=lambda: (_want_ord, _want_ch)),
  code_fold("def choose(n, k):\n"
            "    # first the ordered count,\n    # then the unordered one\n"
            "    # please without math.comb\n"
            "    return (..., ...)\n",
            lambda g: _check_t7(g), task="t7", locked_by="t6",
            solution="def choose(n, k):\n"
                     "    ordered = 1\n"
                     "    for j in range(n, n - k, -1):   # k factors: n, n-1, ...\n"
                     "        ordered *= j\n"
                     "    orders = 1\n"
                     "    for j in range(1, k + 1):       # k!\n"
                     "        orders *= j\n"
                     "    return (ordered, ordered // orders)\n"),
]


def _ans_t7(v):
    if abs(v["ordered"] - _want_ord) > tol():
        return False, ("Multiply %d factors, starting at %d and counting down: %s."
                       % (_k, _n, " · ".join(str(j) for j in range(_n, _n - _k, -1))))
    if abs(v["choose"] - _want_ch) > tol():
        return False, "Divide the ordered count by %d!, the number of orders of the same %d items." % (_k, _k)
    return True, ("Correct: %d ordered, and %d / %d! = %d unordered."
                  % (_want_ord, _want_ord, _k, _want_ch))


def _check_t7(g):
    f = g.get("choose")
    if not callable(f):
        return False, "Define a function called choose(n, k)."
    for n, k in ((6, 3), (4, 0), (4, 4), (49, 6), (_n, _k)):
        try:
            out = f(n, k)
        except Exception as e:
            return False, "choose(%d, %d) raised %r." % (n, k, e)
        bad = _shape(out, ("ordered count", "unordered count"))
        if bad:
            return False, bad
        o, c = _whole(out[0]), _whole(out[1])
        w_ord, w_ch = _fact(n) // _fact(n - k), _comb(n, k)
        if (o, c) == (w_ord, w_ch):
            continue
        if (o, c) == (w_ch, w_ord):
            return False, "The two values are in the wrong order: first the ordered count, then the unordered one."
        if k == 0:
            return False, "Your function does not work for k = 0. Choosing nothing is possible in exactly one way, so start the products with 1."
        if o != w_ord:
            if o == n ** k:
                return False, "You multiply by n every time. Every pick removes one item, so the factors get smaller: n, n − 1, …"
            if o == w_ch:
                return False, "Your first value is already the count without order. Return it as the second value."
            if o == _fact(n):
                return False, "You multiply all the way down to 1. There are only k factors, one per pick."
            if o == w_ord * (n - k) or o * (n - k + 1) == w_ord:
                return False, "The number of factors is off by one. There are exactly k factors, from n down to n − k + 1."
            return False, "The ordered count is not right for n=%d, k=%d. Print the factors: there have to be k of them." % (n, k)
        if c == w_ord:
            return False, "Your second value is still the ordered count. Divide it by k!, the number of orders of the k items."
        if c * k == w_ord:
            return False, "You divide by k. The k items can be put in k! different orders."
        return False, "The unordered count is not right for n=%d, k=%d. It is the ordered count divided by k!." % (n, k)
    return True, "Correct, including 49 choose 6 and both edge cases."


interp = interpretation_box(
  "Before counting it must be clear <b>whether a different order is a different outcome</b>. In the lottery this is not the case: the number is divided by 6!, and there are about 14 million possibilities instead of 10 billion. In a peptide sequence the order matters: there are 20ⁿ sequences, and nothing is divided.")

build_chapter(7, "Choosing without order: the binomial coefficient", figure="Pascal's triangle",
              info=info, viz=viz, practice=practice, interp=interp, locked_by="t6", task="t7")
