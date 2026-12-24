# R5 (22.11.2026, Werkstatt R5-Notebooks) — rewritten for the reading window: hints in steps, a sentence on the kind
# of mistake, Skip and Show solution; the accuracy setting lives under Display (Aa) and its bands are the reading
# window's (an absolute distance: 0.02 / 0.005 / 0.001), drawn as they are.
_intro = note_box(
  "An exercise here answers back. It says whether your number is right, often what kind of mistake it "
  "looks like, and it offers hints step by step — without handing you the result. This chapter explains "
  "what it can and cannot say, and then lets you use it.")

info = note_box(
  ("Press <b>Check</b> and you get, in this order:<br><br><b>Under each box</b> — whether that "
   "number is right yet. A wrong number gets a red frame and the line <i>Not right yet</i> under "
   "it.<br><br><b>A sentence on the mistake</b> — when your number looks like a typical slip. If "
   "the size is right but the sign is not, it says so. If you entered degrees where radians were "
   "asked, it says that instead. Writing these sentences for the mistakes an author expects is most "
   "of the work of writing a chapter") + cite(9) + ((".<br><br><b>Hints in steps</b> — the first hint shows how to start, the next one goes a step "
                                                     "further. You open them yourself, one at a time.<br><br><b>How the check works.</b> A number "
                                                     "counts only when it is rounded correctly: to as many decimals as the exercise asks for (usually "
                                                     "two), and if you give more decimals, those must be right too. The check never says whether you "
                                                     "are too high or too low. After three wrong tries you open the next hint before you can check "
                                                     "again.<br><br><b>The solution comes last.</b> <i>Show solution</i> appears after the last hint "
                                                     "and shows the result.<br><br><b>With an account</b> there are two ways on. <i>Skip</i> marks "
                                                     "the exercise as skipped and opens the next chapter; Contents keeps the mark, so you can find it "
                                                     "again. After <i>Show solution</i> the exercise counts as skipped.<br><br><b>Without an "
                                                     "account</b> you can check, open the hints and see the solution in the same way, but nothing is "
                                                     "kept: every chapter is open, there is no <i>Skip</i>, and a result lasts until you reload the "
                                                     "page. Neither is a punishment: an exercise you cannot leave is a trap, not a checkpoint.")))

# nb192 (22.12.2026): Abbildung 3.1 zeigt die strenge Prüfung — ein schmales Band um das Ergebnis (±0,005, zwei Nachkommastellen)
_BAND = 5e-3

def _render_c03(answer=6.99):
    true = float(TV["chapters"])
    fig, ax = fixed_canvas(figsize=(7.4, 3.6), left=.08, right=.97, top=.86, bottom=.30)
    theme_axes(ax, grid=False)
    lo, hi = true - 0.05, true + 0.05
    ax.set_xlim(lo, hi); ax.set_ylim(0, 3.3)
    drin = abs(answer - true) <= _BAND + 1e-9
    ax.add_patch(plt.Rectangle((true - _BAND, 0.7), 2 * _BAND, 1.9, facecolor=PAL["z2"], alpha=.45, edgecolor=PAL["z2"], lw=1.4, zorder=2))
    ax.text(0.0, 1.03, _nbL("narrow band: counts as right", "schmales Band: zählt als richtig"), fontsize=13, transform=ax.transAxes,
            ha="left", va="bottom", color=PLOT_INK, fontweight="bold", zorder=4)     # über dem Rahmen: die Linie kreuzt den Text nie
    ax.axvline(true, color=PLOT_INK, lw=1.2, ls=":", zorder=3)
    ax.axvline(answer, color=PAL["sum"] if drin else PAL["warn"], lw=2.6, zorder=5)
    ax.set_yticks([]); ax.set_xticks([true - 0.04, true - 0.02, true, true + 0.02, true + 0.04])
    ax.tick_params(axis="x", labelsize=11, pad=4)
    ax.set_xlabel(_nbL("what you enter (dotted: the result)", "was du eingibst (gepunktet: das Ergebnis)"), labelpad=10)
    return fig

def _read_c03(answer=6.99):
    true = float(TV["chapters"])
    return readout([(_nbL("your entry", "deine Eingabe"), "%.2f" % answer), (_nbL("result", "Ergebnis"), "%g" % true),
                    (_nbL("counts as right", "zählt als richtig"), _nbL("yes", "ja") if abs(answer - true) <= _BAND + 1e-9 else _nbL("no", "nein"))])

viz = [viz_intro_box("",
    "The check drawn as it is: one narrow band around the result. Move <b>answer</b> in steps of 0.01 — only the correctly "
    "rounded value lies inside. Typing more decimals makes the band narrower still, never wider.")]
viz += slider_plot(_render_c03,
    {"answer": FloatSlider(value=float(TV["chapters"]) - 0.01,
                           min=float(TV["chapters"]) - 0.05,
                           max=float(TV["chapters"]) + 0.05,
                           step=0.01, readout_format=".2f", description=_nbL("answer", "Antwort"))},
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
    + ("<div>Give the number still <b>open</b>, and your <b>pass rate</b> in percent (solved divided by "
       "the total). Enter the percentage with two decimals. (Wrong answers also open the next chapter; "
       "they are no longer <i>open</i>.)</div>")),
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
  ("A check that only says <i>wrong</i> teaches nothing, and a check that says <i>the answer is "
   "4.7</i> ends the exercise. Everything in this chapter sits between those two: a line under each "
   "box, a sentence on the mistake, hints in steps — and the solution only at the end."))

build_chapter(3, "How an exercise answers back", figure="One narrow band, one result", info=info, intro=_intro, viz=viz,
              practice=practice, interp=interp, task="t3", locked_by="t2")
