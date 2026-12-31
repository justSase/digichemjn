_intro = (
  "Σ and Π are <b>short notations</b> for sums and products" + cite(1) + ". The index j runs from the lower limit to the upper limit in steps of 1. The terms to the right of the symbol are added or multiplied.")

info = concept_box(_intro,
    [r"$\sum_{j=m}^{n} a_j = a_m + a_{m+1} + \dots + a_n$",
    r"$\prod_{j=m}^{n} a_j = a_m \cdot a_{m+1} \cdot \dots \cdot a_n$"],
    variables=[("j", "the index: a counting variable that does not occur in the result"),
               ("m", "where the index starts (inclusive)"),
               ("n", "where it stops (inclusive)"),
               ("aⱼ", "the term: an expression that depends on j")],
    extra_html=(
      "<div style='max-width:800px;margin:14px auto 0;text-align:justify;line-height:1.6'>"
      "Both limits are <b>inclusive</b>. Example: "
      + imath(r"\sum_{j=3}^{7} j^2 = 9+16+25+36+49 = 135") + " has five terms, not four. "
      "(Python's <code>range(3, 8)</code> does not include the end value, so the upper limit plus 1 is given there.)<br><br>The <b>factorial</b> is the product of the first n natural numbers: "
      + imath(r"n! = \prod_{j=1}^{n} j = n\cdot(n-1)\cdot\ldots\cdot2\cdot1") + ", so "
      + imath("5! = 120") + ". By convention " + imath("0! = 1") + " — the empty product, the "
      "same way an empty sum is 0.</div>"))


def _render_c06(n=6, m=1, mode=0):
    """The terms as bars, and the running total drawn on top of them."""
    n, m, mode = int(n), int(m), int(mode)
    if m > n:
        m = n
    js = np.arange(m, n + 1)
    terms = js.astype(float) ** 2 if mode == 0 else js.astype(float)
    fig, ax = fixed_canvas(figsize=(6.8, 3.8), left=.12, right=.88, top=.93, bottom=.17)
    ax.set_xlim(0.3, 9.7)
    ax.set_xticks(range(1, 10))
    theme_axes(ax, grid=True)
    ax.set_ylim(0, 92 if mode == 0 else 11)
    ax.bar(js, terms, width=.62, color=PAL["z2"], alpha=.75, zorder=3)
    for j, t in zip(js, terms):
        ax.text(j, t + (2.5 if mode == 0 else .3), "%d" % t, ha="center",
                fontsize=8.5, color=PLOT_INK, zorder=4)
    ax.set_xlabel("j", color=PLOT_INK, fontsize=11)
    ax.set_ylabel("aⱼ = j²" if mode == 0 else "aⱼ = j", color=PLOT_INK, fontsize=11)
    # the accumulation on its own axis: a sum grows, a product runs away
    ax2 = ax.twinx()
    run = np.cumsum(terms) if mode == 0 else np.cumprod(terms)
    ax2.plot(js, run, "o-", color=PAL["sum"], lw=2.0, ms=6, zorder=5)
    ax2.tick_params(colors=PAL["sum"], labelcolor=PAL["sum"], labelsize=9)
    for sp in ax2.spines.values():
        sp.set_color(PLOT_INK); sp.set_linewidth(1.0)
    # R5 (22.11.2026): FIXED AXES (tests/test_fixed.py) — the running total had a limit that followed the data, so the
    # axis moved with every step. Σ: 0 … 320 (the largest sum, 1² + … + 9² = 285); Π on a log axis 1 … 10⁶ (9! = 362 880)
    ax2.set_ylabel("running Σ" if mode == 0 else "running Π (log)", color=PAL["sum"], fontsize=11)
    if mode == 0:
        ax2.set_ylim(0, 320)
    else:
        ax2.set_yscale("log"); ax2.set_ylim(1, 1e6)
    return fig


def _read_c06(n=6, m=1, mode=0):
    n, m, mode = int(n), int(m), int(mode)
    if m > n:
        m = n
    js = np.arange(m, n + 1)
    terms = js.astype(float) ** 2 if mode == 0 else js.astype(float)
    total = float(terms.sum()) if mode == 0 else float(np.prod(terms))
    return readout([("number of terms", str(len(js)))],
                   [("written out", " %s " % ("+" if mode == 0 else "·")
                     .join("%d" % t for t in terms))],
                   [(_nbL("result", "Ergebnis"), "%d" % total)])


viz = [viz_intro_box("",
    "The bars are the individual terms; the green line is the running total. Move the lower "
    "limit and count the bars — <b>both limits are included</b>, so j from 3 to 7 is five terms. "
    "Then switch <b>Σ / Π</b> to the product and watch the right-hand axis: the same numbers, "
    "multiplied instead of added, grow so fast that the axis is logarithmic. In chapter 7 most of these factors cancel.")]
viz += slider_plot(_render_c06,
                   {"mode": IntSlider(value=0, min=0, max=1, step=1, description="Σ / Π"),
                    "m": IntSlider(value=1, min=1, max=9, step=1, description="from j ="),
                    "n": IntSlider(value=6, min=1, max=9, step=1, description="to j =")},
                   readout_fn=_read_c06, plan="mg6", rahmen=("mode",))

# R5 (23.11.2026): own names — c07 sets _n again (choose), and the Lab called hint and check of exercise 6 later with
# that _n ("ends at 6, 5 terms" for a sum to 8: py_e38_p2 D1)
_m6, _n6, _f6 = TV["m_sum"], TV["n_sum"], TV["fact"]
_sum_want = sum(j * j for j in range(_m6, _n6 + 1))
_fact_want = 1
for _j in range(1, _f6 + 1):
    _fact_want *= _j

practice = [
  exercise_box("", taskline("<b>Two values, both written out by hand.</b>")
      + formula_line(r"$\sum_{j=%d}^{%d} j^2 ,\qquad %d!$" % (_m6, _n6, _f6))
      + "<div>Write the sum out term by term before adding. Remember that <b>both</b> limits belong to "
        "the sum.</div>"),
  numeric_answer([("s", "Σ j² ="), ("f", "%d! =" % _f6)],
                 lambda v: _ans_t6(v), task="t6",
                 answer=lambda: {"s": _sum_want, "f": _fact_want},
                 wrong=lambda: [
                   ("s", sum(j * j for j in range(_m6, _n6)), "You stopped one term early. The upper limit belongs to the sum too."),
                   ("s", sum(range(_m6, _n6 + 1)), "You added the j themselves. Square each one first, then add."),
                   ("s", sum(range(_m6, _n6 + 1)) ** 2, "You added first and squared afterwards. Here every term is squared by itself, then you add."),
                   ("s", sum(j * j for j in range(1, _n6 + 1)), "You started at 1. Look at the lower limit under the Σ."),
                   ("s", sum(j * j for j in range(_m6 + 1, _n6 + 1)), "The first term is missing. The lower limit belongs to the sum too."),
                   ("s", 2 * sum(range(_m6, _n6 + 1)), "You doubled the j. j² means j · j."),
                   ("f", _f6 * (_f6 + 1) // 2, "You added the numbers from 1 up. A factorial multiplies them."),
                   ("f", _fact_want // _f6, "The last factor is missing. The number in front of the ! is multiplied in too."),
                   ("f", _f6 ** 2, "You squared the number. A factorial multiplies all whole numbers from 1 up to it."),
                 ]),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t6", lambda: [
    "Write the sum out term by term: one square for every j from the lower to the upper limit, both limits included. The factorial is the product of all whole numbers from 1 up to the number.",
    "The sum starts at %d and ends at %d, so it has %d terms: %d² + … + %d². The factorial %d! is the product 1 · 2 · … · %d." % (_m6, _n6, _n6 - _m6 + 1, _m6, _n6, _f6, _f6),
  ], forbid=lambda: (_sum_want, _fact_want)),
  code_fold("def sigma_pi(m, n, k):\n"
            "    # sum of j*j, j from m to n\n"
            "    # (n included), and k!\n"
            "    return (..., ...)\n",
            lambda g: _check_t6(g), task="t6", locked_by="t5",
            solution="def sigma_pi(m, n, k):\n"
                     "    # range(m, n + 1): the +1 is the inclusive upper limit\n"
                     "    s = sum(j * j for j in range(m, n + 1))\n"
                     "    f = 1\n"
                     "    for j in range(1, k + 1):\n"
                     "        f *= j\n"
                     "    return (s, f)\n"),
]


def _ans_t6(v):
    if abs(v["s"] - _sum_want) > tol():
        return False, ("Write it out: %s. There are %d terms."
                       % (" + ".join("%d²" % j for j in range(_m6, _n6 + 1)), _n6 - _m6 + 1))
    if abs(v["f"] - _fact_want) > tol():
        return False, ("%d! = %s." % (_f6, " · ".join(str(j) for j in range(_f6, 0, -1))))
    return True, ("Correct: %d terms giving %d, and %d! = %d."
                  % (_n6 - _m6 + 1, _sum_want, _f6, _fact_want))


def _check_t6(g):
    f = g.get("sigma_pi")
    if not callable(f):
        return False, "Define a function called sigma_pi(m, n, k)."
    for m, n, k in ((3, 7, 5), (1, 1, 1), (2, 4, 0), (_m6, _n6, _f6)):
        try:
            out = f(m, n, k)
        except Exception as e:
            return False, "sigma_pi(%d, %d, %d) raised %r." % (m, n, k, e)
        bad = _shape(out, ("sum", "factorial"))
        if bad:
            return False, bad
        # R5 (23.11.2026): without `import math` inside the check — the reading window takes a check along only with
        # names it can find in the notebook (_nbrw_pysrc: "math" was unknown, so Code 6 stayed open after a correct run)
        s_want, f_want, plain_sum = 0, 1, 0
        for j in range(m, n + 1):
            s_want += j * j
            plain_sum += j
        for j in range(1, k + 1):
            f_want *= j
        s, p = _whole(out[0]), _whole(out[1])
        if (s, p) == (s_want, f_want):
            continue
        if (s, p) == (f_want, s_want):
            return False, "The two values are in the wrong order: first the sum, then the factorial."
        if s != s_want:
            if s == s_want - n * n:
                return False, "Your sum stops one term early. range(m, n) leaves n out, but the upper limit belongs to the sum."
            if s == plain_sum:
                return False, "You add the j themselves. Each term is j * j."
            if s == plain_sum ** 2:
                return False, "You add first and square afterwards. Square every term by itself."
            if s == s_want - m * m:
                return False, "The first term is missing. The lower limit belongs to the sum too."
            return False, "The sum is not right for m=%d, n=%d. Print the terms one by one and compare them with your list." % (m, n)
        if k == 0:
            return False, "Your factorial does not work for k = 0. The empty product is 1, so start with 1."
        if p == 0:
            return False, "Your product is 0. Start with 1, not with 0, and let the first factor be 1."
        if p == k * (k + 1) // 2:
            return False, "You add the numbers from 1 to k. A factorial multiplies them."
        if p * k == f_want:
            return False, "The last factor is missing. range(1, k) leaves k out."
        return False, "The factorial is not right for k=%d. Print the product after every step." % k
    return True, "Correct, including the single-term sum and 0! = 1."


interp = interpretation_box(
  "The mean, the variance, the sum of squared residuals and the Fourier series are sums with different terms and are written with Σ. <b>First read off the limits and determine the number of terms</b>: from m to n there are n − m + 1.")

build_chapter(6, "Σ, Π and the factorial", figure="Terms and running total",
              info=info, viz=viz, practice=practice, interp=interp, locked_by="t5", task="t6")
