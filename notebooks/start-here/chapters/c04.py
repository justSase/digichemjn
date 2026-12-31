# Chapter 4: an exercise with two hints and the solution.
info = concept_box("In the lab it is usually the other way round: you measure A and look for the concentration. Rearrange the "
                   "formula for c.", r"$c = \dfrac{A}{\varepsilon \cdot d}$")

_a4 = TV["a4"]
on_reseed(lambda: globals().update(_a4=TV["a4"]))

def _ans_c04(v):
    if abs(v["c"] - _a4 / 10) > tol():
        return False, "Not yet. Divide A by the product of ε and d."
    return True, "Correct: c = A / (ε · d)."

practice = [
  personal(lambda: exercise_box("", taskline("<b>How large is the concentration in mmol/L?</b>")
      + "<div>The dye has ε = 5 L/(mmol·cm), the cuvette is d = 2 cm thick. You measured <b>A = %s</b>.</div>" % ("%.1f" % _a4))),
  numeric_answer([("c", "c =")], _ans_c04, task="t4", answer=lambda: {"c": _a4 / 10},
                 wrong=lambda: [
                   ("c", _a4 / 5, "You divided by ε only. The path length d is a factor too."),
                   ("c", _a4 / 2, "You divided by d only. The coefficient ε is a factor too."),
                   ("c", _a4 * 10, "You multiplied by ε and d. To get c, divide A by both."),
                   ("c", _a4 / 7, "You added ε and d. In the formula they are multiplied."),
                   ("c", _a4 / 5 * 2, "You divided by ε and then multiplied by d. Divide by both."),
                 ]),
  hint_steps("t4", lambda: ["First compute ε · d. Then divide A by it.", "Working: c = %s / (5 · 2)." % ("%.1f" % _a4)],
             forbid=lambda: (_a4 / 10,)),
]

interp = interpretation_box("One measurement and two known values give the concentration. This is how a photometer is used in the lab.")

build_chapter(4, "Find the concentration", info=info, practice=practice, interp=interp, task="t4")
