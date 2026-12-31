# Chapter 3: a number to type and check (personal value c).
info = note_box("With ε, c and d you can say in advance what the photometer will show. Example: ε = 5 L/(mmol·cm), "
                "c = 0.10 mmol/L and d = 2 cm give A = 5 · 0.10 · 2 = 1. All units cancel out.")

_c3 = TV["c3"]
on_reseed(lambda: globals().update(_c3=TV["c3"]))

def _ans_c03(v):
    if abs(v["A"] - 5 * _c3) > tol():
        return False, "Not yet. Multiply the three values: ε · c · d."
    return True, "Correct: A = ε · c · d."

practice = [
  personal(lambda: exercise_box("", taskline("<b>How large is the absorbance?</b>")
      + "<div>The dye has ε = 5 L/(mmol·cm), the cuvette is d = 1 cm thick. Your personal value is <b>c = %s mmol/L</b>.</div>"
      % ("%.2f" % _c3))),
  numeric_answer([("A", "A =")], _ans_c03, task="t3", answer=lambda: {"A": 5 * _c3},
                 wrong=lambda: [
                   ("A", 5 + _c3 + 1, "You added. In A = ε · c · d the three values are multiplied."),
                   ("A", _c3, "That is the concentration itself. The coefficient ε is a factor too."),
                   ("A", _c3 / 5, "You divided by ε. In A = ε · c · d the three values are multiplied."),
                   ("A", 5 / _c3, "You divided by c. In A = ε · c · d the three values are multiplied."),
                 ]),
  hint_steps("t3", lambda: ["Put the three values into A = ε · c · d.", "Working: A = 5 · %s · 1." % ("%.2f" % _c3)],
             forbid=lambda: (5 * _c3,)),
]

interp = interpretation_box("The absorbance is the product of three values. If you know two of them and A, you find the third.")

build_chapter(3, "Predict the absorbance", info=info, practice=practice, interp=interp, task="t3")
