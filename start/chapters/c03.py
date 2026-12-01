# R5 (22.11.2026, Werkstatt R5-Notebooks) — rewritten for the reading window: hints in steps, a sentence on the kind
# of mistake, Skip and Show solution; the accuracy setting lives under Display (Aa) and its bands are the reading
# window's (an absolute distance: 0.02 / 0.005 / 0.001), drawn as they are.
_intro = note_box(
  "An exercise here answers back. It says whether your number is right, often what kind of mistake it "
  "looks like, and it offers hints step by step — without handing you the result. This chapter explains "
  "what it can and cannot say, and then lets you use it.")

info = note_box(
  "Press <b>Check</b> and you get, in this order:<br><br>"
  "<b>Under each box</b> — whether that number is right yet. A wrong number is never shown in red: red is "
  "kept for something that has really gone wrong, such as code that stops with an error.<br><br>"
  "<b>A sentence on the mistake</b> — when your number looks like a typical slip. If the size is right but "
  "the sign is not, it says so. If you entered degrees where radians were asked, it says that instead. "
  "Writing these sentences for the mistakes an author expects is most of the work of writing a "
  "chapter" + cite(9) + ".<br><br>"
  "<b>Hints in steps</b> — the first hint shows how to start, the next one goes a step further. You open "
  "them yourself, one at a time.<br><br>"
  "<b>How strictly is it checked?</b> Under <i>Display</i> (Aa) you choose <i>Generous</i>, "
  "<i>Normal</i> or <i>Strict</i>. It changes two things and nothing else: how close a number has to "
  "be before it counts, and whether hints appear at all — <i>Strict</i> shows none. It never changes "
  "which exercises exist or what they ask.<br><br>"
  "<b>Two ways on.</b> <i>Skip</i> marks the exercise as skipped and opens the next chapter; Contents "
  "keeps the mark, so you can find it again. <i>Show solution</i> shows the result, and the exercise then "
  "counts as skipped. Neither is a punishment: an exercise you cannot leave is a trap, not a checkpoint.")

_BANDS = [("Generous", 2e-2, PAL["sum"], 2.6), ("Normal", 5e-3, PAL["z2"], 1.7), ("Strict", 1e-3, PAL["warn"], 0.8)]

def _render_c03(answer=7.0):
    true = float(TV["chapters"])
    fig, ax = fixed_canvas(figsize=(7.4, 3.6), left=.08, right=.97, top=.92, bottom=.24)
    theme_axes(ax, grid=False)
    lo, hi = true - 0.03, true + 0.03
    ax.set_xlim(lo, hi); ax.set_ylim(0, 3.5)
    for name, t, col, y in _BANDS:
        ax.add_patch(plt.Rectangle((true - t, y - .28), 2 * t, .56, facecolor=col,
                                   alpha=.45, edgecolor=col, lw=1.4, zorder=2))
        ax.text(lo + (hi - lo) * .02, y, name, fontsize=13, va="center",
                color=PLOT_INK, fontweight="bold", zorder=4)
    ax.axvline(true, color=PLOT_INK, lw=1.2, ls=":", zorder=3)
    ax.axvline(answer, color=PAL["z"], lw=2.4, zorder=5)
    ax.set_yticks([]); ax.set_xlabel("what you enter (the dotted line is the result)")
    return fig

def _read_c03(answer=7.0):
    true = float(TV["chapters"])
    d = abs(answer - true)
    passes = [n for n, t, _c, _y in _BANDS if d <= t + 1e-12]
    return readout([("your entry", "%.3f" % answer), (_nbL("result", "Ergebnis"), "%g" % true),
                    (_nbL("distance", "Abstand"), "%.3f" % d),
                    ("accepted by", ", ".join(passes) if passes else "none of the three")])

viz = [viz_intro_box("",
    "The three settings drawn as what they are: three widths around the same result. Move <b>answer</b> "
    "and watch which bands still contain it. Note how little <i>Strict</i> forgives — and that no setting "
    "moves the centre.")]
viz += slider_plot(_render_c03,
    {"answer": FloatSlider(value=float(TV["chapters"]) - 0.004,
                           min=float(TV["chapters"]) - 0.03,
                           max=float(TV["chapters"]) + 0.03,
                           step=0.001, readout_format=".3f", description="answer")},
    readout_fn=_read_c03)

_C, _S, _K, _F = TV["chapters"], TV["solved"], TV["skipped"], TV["failed"]

def _ans_c03(v):
    want_open = _C - _S - _K - _F
    want_pct = 100.0 * _S / _C
    if abs(v["open"] - want_open) > tol():      # R5: the band of the level, as in the reading window (py_e38_p2 D4)
        if abs(v["open"] - (_C - _S)) < 0.5:
            return False, ("You subtracted only the solved ones. Skipped exercises and wrong answers "
                           "are settled too — they are no longer open.")
        return False, ("Not yet. Of %d exercises, %d are solved, %d skipped and %d answered wrongly; "
                       "everything else is still open." % (_C, _S, _K, _F))
    if abs(v["pct"] - want_pct) > 0.006:          # R5: two decimals, as the reading window checks it (answer=)
        if abs(v["pct"] - 100.0 * (_S + _K) / _C) < 0.6:
            return False, ("You counted the skipped ones as passed. Skipped is not solved — that is why "
                           "the two are kept apart.")
        return False, ("The pass rate is solved ÷ total, as a percentage: %d ÷ %d. You entered "
                       "%.2f %%." % (_S, _C, v["pct"]))
    return True, ("Correct: %d still open, and a pass rate of %.2f %%. Notice that the pass rate "
                  "says nothing about the %d you skipped — which is the point of chapter 4."
                  % (want_open, want_pct, _K))

practice = [
  exercise_box("", taskline(
    "<b>Your imagined course has " + str(_C) + " exercises.</b> You have solved <b>" + str(_S) +
    "</b>, skipped <b>" + str(_K) + "</b> and answered <b>" + str(_F) + "</b> wrongly.")
    + "<div>Give the number still <b>open</b>, and your <b>pass rate</b> in percent (solved "
      "divided by the total). Enter the percentage with two decimals — and before you press "
      "<i>Check</i>, set <i>Display › How strictly is it checked?</i> to <i>Generous</i> and then to "
      "<i>Strict</i> and watch the hints change. (Wrong answers also open the next chapter; they are no longer <i>open</i>.)</div>"),
  numeric_answer([("open", "still open ="), ("pct", "pass rate [%] =")], _ans_c03, task="t3",
                 answer=lambda: {"open": _C - _S - _K - _F, "pct": (100.0 * _S / _C, 0.006)}),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t3", lambda: [
    "Every exercise is in exactly one state: solved, skipped, answered wrongly or still open. The pass rate counts only the solved ones, out of all of them.",
    "Take the %d exercises and subtract the solved (%d), the skipped (%d) and the wrong ones (%d): what is left is open. For the pass rate divide %d by %d and multiply by 100." % (_C, _S, _K, _F, _S, _C),
  ], forbid=lambda: (_C - _S - _K - _F, 100.0 * _S / _C)),
  code_fold(
    "# Return (open, pass_rate_percent) for a notebook with these tallies.\n"
    "\n"
    "def tally(total, solved, skipped, failed):\n"
    "    still_open = ...\n"
    "    pass_rate  = ...\n"
    "    return (still_open, pass_rate)\n",
    lambda g: _check_c03(g), task="t3", locked_by="t1",
    task_text="Write <code>tally(total, solved, skipped, failed)</code> that returns the number still open and "
              "the pass rate in percent (solved divided by total).",
    solution="def tally(total, solved, skipped, failed):\n"
             "    still_open = total - solved - skipped - failed\n"
             "    pass_rate  = 100.0 * solved / total\n"
             "    return (still_open, pass_rate)\n"),
]

def _check_c03(g):
    f = g.get("tally")
    if not callable(f):
        return False, "Define a function called tally(total, solved, skipped, failed)."
    for args in ((10, 4, 2, 1), (_C, _S, _K, _F), (8, 8, 0, 0)):
        try:
            out = f(*args)
        except Exception as e:
            return False, "tally%r raised %r." % (args, e)
        if not isinstance(out, (tuple, list)) or len(out) != 2:
            return False, "Return exactly two values: (still_open, pass_rate)."
        t, s, k, x = args
        if out[0] != t - s - k - x:
            return False, ("For %r the open count should be %d." % (args, t - s - k - x))
        if abs(out[1] - 100.0 * s / t) > 1e-6:
            return False, "The pass rate is a percentage: 100 · solved / total."
    return True, "Both values, and the skipped ones correctly excluded from the pass rate."

interp = interpretation_box(
  "A check that only says <i>wrong</i> teaches nothing, and a check that says <i>the answer is "
  "4.7</i> ends the exercise. Everything in this chapter sits between those two, and so does the "
  "accuracy setting: it moves the width of the band, never the centre. Set it where the feedback is "
  "useful to you rather than where it flatters you — nobody else sees it.")

build_chapter(3, "How an exercise answers back", figure="Three widths, one result", info=info, intro=_intro, viz=viz,
              practice=practice, interp=interp, task="t3", locked_by="t2")
