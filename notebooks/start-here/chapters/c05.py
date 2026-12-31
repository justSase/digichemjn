# Chapter 5: a very short coding exercise (lines of at most 34 characters: they fit on a phone).
info = note_box("If you have many measurements, let Python do the arithmetic. A function takes the values and returns the result.")

practice = [
  exercise_box("", taskline("<b>What happens to A when you double both c and d?</b>")
      + "<div>ε stays the same.</div>"),
  choice_answer("The absorbance A", ["stays the same.", "becomes twice as large.", "becomes four times as large."],
                lambda i, label: (True, "Correct: 2 · 2 = 4.") if i == 2 else (False, "Not yet. Both values are factors of the product."),
                task="t5", answer=lambda: 2,
                wrong=lambda: [
                  (0, "Both values are factors of the product. A larger factor makes the product larger."),
                  (1, "That is what one of the two does. The other one is doubled as well."),
                ]),
  hint_steps("t5", ["c and d are both factors in A = ε · c · d.", "Working: ε · (2 · c) · (2 · d)."],
             forbid=("becomes four times as large.",)),
  code_fold("def absorbance(e, c, d):\n    return ...\n", lambda g: _check_c05(g), task="t5",
            task_text="Write <code>absorbance(e, c, d)</code> that returns e · c · d. Example: <code>absorbance(5, 0.1, 2)</code> → <code>1.0</code>.",
            solution="def absorbance(e, c, d):\n    return e * c * d\n"),
]

def _check_c05(g):
    f = g.get("absorbance")
    if not callable(f):
        return False, "Define a function absorbance(e, c, d)."
    for e, c, d in ((6.2, 0.05, 2), (5, 0.1, 2), (3, 0, 1)):
        try:
            v = f(e, c, d)
        except Exception as x:
            return False, "absorbance(%g, %g, %g) raised %r." % (e, c, d, x)
        bad = _shape(v, "absorbance")
        if bad:
            return False, bad
        if abs(v - e * c * d) <= 1e-9:
            continue
        if abs(v - (e + c + d)) < 1e-9:
            return False, "You add the three values. The law multiplies them, in Python with *."
        if abs(v - e * c) < 1e-9:
            return False, "The path length d is missing. It is a factor too."
        if abs(v - e * d) < 1e-9 or abs(v - c * d) < 1e-9:
            return False, "One factor is missing. All three values belong into the product."
        if c and abs(v - e * d / c) < 1e-9 or d and abs(v - e * c / d) < 1e-9:
            return False, "You divide by one of the values. All three are multiplied."
        return False, "For absorbance(%g, %g, %g) you get %g. Work it out by hand and compare." % (e, c, d, v)
    return True, "Correct."

interp = interpretation_box("A formula becomes a function: write it once, use it for every measurement.")

build_chapter(5, "Let Python compute", info=info, practice=practice, interp=interp, task="t5")
