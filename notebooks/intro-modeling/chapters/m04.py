_intro = (
  "<b>Key idea and link to the previous chapters.</b> Now the conceptual model becomes concrete. Take a "
  "single dose into a vein. The drug spreads into one well-mixed space (a compartment), and the body "
  "removes it at a rate proportional to its concentration. Then the concentration falls "
  "<b>exponentially</b> with time. This one-compartment, first-order model is the basis of clinical "
  "pharmacokinetics" + cite(4) + ".")

info = concept_box(_intro, r"$C(t) = C_0\,e^{-k\,t}$",
    variables=[("C(t)", "drug concentration at time t (mg/L)"),
               ("C&#8320;", "initial concentration just after the dose (mg/L)"),
               ("k", "first-order elimination rate constant (1/h)"),
               ("t", "time since the dose (h)")])

_m04t = np.linspace(0, 12, 200)

def _render_m04(C0=100.0, k=0.35):
    # FIXED frame: 0 … 12 h, 0 … 160 mg/L (the C0 slider ends at 150)
    fig, ax = fixed_canvas(figsize=(6.6, 3.9), left=.12, right=.97, top=.95, bottom=.15)
    theme_axes(ax)
    ax.set_xlim(0, 12); ax.set_ylim(0, 160)
    ax.scatter(t_obs, c_obs, color=PAL["ghost"], s=26, zorder=3, label="data (simulated)")
    ax.plot(_m04t, pk(_m04t, C0, k), color=PAL["z"], lw=2.5, label="model")
    th = np.log(2) / k
    if th <= 12:
        ax.plot([th, th], [0, C0 / 2], ls=":", color=PAL["z2"], lw=1.4)
        ax.plot([0, th], [C0 / 2, C0 / 2], ls=":", color=PAL["z2"], lw=1.4)
    ax.set_xlabel("time (h)"); ax.set_ylabel("concentration (mg/L)")
    theme_legend(ax, loc="upper right")
    return fig

def _read_m04(C0=100.0, k=0.35):
    return readout([("half-life", "%.2f h" % (np.log(2) / k)), ("AUC = C₀/k", "%.0f mg·h/L" % (C0 / k))])

viz = [viz_intro_box("",
        "The curve is the model and the pale points are the simulated measurements. The initial "
        "concentration sets where the curve starts. The elimination rate constant sets how fast it falls. "
        "The half-life (dotted), the time until half the drug is gone, is ln(2) divided by that rate. Try a "
        "small rate near 0.15 for a drug the body clears slowly, and a large rate near 0.7 for one it clears "
        "fast. Then adjust the initial concentration until the red curve runs through the points. Finding "
        "those two numbers by eye is the calibration problem of the next chapter.")]
viz += slider_plot(_render_m04, {"C0": FloatSlider(value=100.0, min=50, max=150, step=1, description="C0"),
                                 "k":  FloatSlider(value=0.35, min=0.1, max=0.8, step=0.01,
                                                   readout_format=".2f", description="k")},
                   readout_fn=_read_m04)

# 2026-09-27 (Inhalt, ML/Mod-Aufgaben; eingebaut E10 Teil 4) — the standard pair.
def _tv_m04():
    global _q4C0, _q4k, _q4t, _Q4h, _Q4c
    _q4C0, _q4k, _q4t = TV["pk_C0"], TV["pk_k"], TV["pk_t"]
    _Q4h = float(np.log(2) / _q4k)
    _Q4c = float(_q4C0 * np.exp(-_q4k * _q4t))
_tv_m04()
on_reseed(_tv_m04)

def _check_t4(ns):
    f = ns.get("pk_numbers")
    if not callable(f): return False, "Define a function called pk_numbers(C0, k, t)."
    # k is NOT ln 2: with k = ln 2 the swapped fraction k/ln 2 also gives 1
    # and the check could not tell them apart (found by test_checks, 27.09.)
    for C0, k, t in ((100.0, 0.5, 3.0), (80.0, 0.2, 4.0)):
        out = f(C0, k, t)
        bad = _shape(out, ("half-life", "concentration at time t"))
        if bad: return False, bad
        h, c = out
        H, C = np.log(2) / k, C0 * np.exp(-k * t)
        if np.isclose(h, H) and np.isclose(c, C): continue
        if h == 0 and c == 0: return False, "You are still returning the placeholder. Put your own calculation there."
        if np.isclose(h, C) and np.isclose(c, H): return False, "The two values are in the wrong order: first the half-life, then the concentration."
        if not np.isclose(h, H):
            if np.isclose(h, np.log10(2) / k): return False, "You take log10. The half-life needs the natural logarithm, in numpy np.log."
            if np.isclose(h, k / np.log(2)) or np.isclose(h, k * np.log(2)): return False, "Half-life = ln 2 <b>divided</b> by k."
            if np.isclose(h, 1 / k): return False, "That is 1/k. After that time a good third is left, not half."
            return False, "The half-life is not right yet. After it, C0·e^(−k·t) has fallen to C0/2: solve that for t."
        if np.isclose(c, C0 * np.exp(k * t)): return False, "The concentration must fall: e^(−k·t)."
        if np.isclose(c, C0 * np.exp(-k)): return False, "The time t is missing in the exponent."
        if np.isclose(c, np.exp(-k * t)): return False, "That is the fraction that is left. Multiply it by C0."
        if np.isclose(c, C0 * (1 - k * t)): return False, "That is a straight line. First-order elimination is exponential."
        return False, "The half-life is right, the concentration is not yet. Put C0, k and t into C0·e^(−k·t)."
    return True, "Half-life and remaining concentration both right."

def _ans_t4(v):
    h, c = v["h"], v["c"]
    if not _near(h, _Q4h):
        return False, "Set C(t½) = C0/2 in C0·e<sup>−k·t</sup>: that gives t½ = ln 2 / k."
    if _near(c, _Q4c):
        return True, ("Right: t½ = %s h, and after %d h %s mg/L are left. That is %s half-lives, so a fraction "
                      "(1/2)<sup>%s</sup>." % (fnum(_Q4h), _q4t, fnum(_Q4c), fnum(_q4t / _Q4h), fnum(_q4t / _Q4h)))
    return False, "C(t) = C0·e<sup>−k·t</sup> with your three numbers."

practice = [
  personal(lambda: exercise_box("",
      taskline("<b>Two numbers every pharmacist asks for.</b>")
      + formula_line(r"$t_{1/2}=\dfrac{\ln 2}{k},\qquad C(t)=C_0\,e^{-k\,t}$")
      + "<div>After an intravenous dose the concentration starts at <b>C₀ = %g mg/L</b> and is "
        "eliminated with <b>k = %g h⁻¹</b>. What is the half-life, and what concentration is left "
        "after <b>%d h</b>? The sliders above let you check the curve.</div>" % (_q4C0, _q4k, _q4t))),
  numeric_answer([("h", "t½ [h] ="), ("c", "C [mg/L] =")], _ans_t4, task="t4", answer=lambda: {"h": (_Q4h, _tol_m(_Q4h)), "c": (_Q4c, _tol_m(_Q4c))},
                 wrong=lambda: [
                   ("h", np.log10(2) / _q4k, "You took log₁₀. The model has e in it, so it needs the natural logarithm: ln 2 ≈ 0.693."),
                   ("h", _q4k / np.log(2), "The fraction is upside down. ln 2 stands on top, k below."),
                   ("h", 1 / _q4k, "That is 1/k. After that time only a good third is left, not half."),
                   ("h", np.log(2) * _q4k, "You multiplied by k. A larger k means faster elimination and a shorter half-life, so divide."),
                   ("h", 0.5 / _q4k, "You divided 0.5 by k. The half has to go through the logarithm first."),
                   ("c", _q4C0 * np.exp(_q4k * _q4t), "Your concentration grows. The exponent has a minus sign."),
                   ("c", _q4C0 * (1 - _q4k * _q4t), "That is a straight-line decrease. First-order elimination is exponential."),
                   ("c", _q4C0 * np.exp(-_q4k), "The time is missing in the exponent. That is the value after one hour."),
                   ("c", np.exp(-_q4k * _q4t), "That is the fraction that is left. Multiply it by C₀."),
                   ("c", _q4C0 / 2, "That is the concentration after one half-life. Use the time from the exercise."),
                 ]),
  hint_steps("t4", lambda: [
    "The half-life is the time after which the concentration has fallen to half of C₀. Put that into "
    "the model: C₀·e<sup>−k·t½</sup> = C₀/2, so e<sup>−k·t½</sup> = 1/2. Take the natural log: "
    "t½ = ln 2 / k. For the concentration left, put your time into C(t) = C₀·e<sup>−k·t</sup>.",
    "With your numbers: t½ = ln 2 / %g, with ln 2 ≈ 0.693. The exponent for the second box is "
    "k · t = %g · %d; the concentration is %g times e to the power of minus that."
    % (_q4k, _q4k, _q4t, _q4C0),
  ], forbid=lambda: (_Q4h, _Q4c)),
  code_fold("import numpy as np\n\n"
            "def pk_numbers(C0, k, t):\n"
            "    # first the half-life,\n    # then the concentration at t\n"
            "    return 0.0, 0.0\n",
            lambda g: _check_t4(g), task="t4", locked_by="t3",
            task_text=('Write <code>pk_numbers(C0, k, t)</code> that returns, for first-order elimination '
                       'C(t) = C0·e<sup>−kt</sup>, the half-life and the concentration left at time t, as '
                       'a pair. '
                       'Example: <code>pk_numbers(100, 0.5, 2)</code> → <code>(1.386…, 36.79…)</code>.'),
            solution="import numpy as np\n\n"
                     "def pk_numbers(C0, k, t):\n"
                     "    return float(np.log(2) / k), float(C0 * np.exp(-k * t))\n"),
]

interp = interpretation_box(
    "Two parameters fix this model completely: the starting concentration and the elimination rate. Every "
    "pharmacokinetic quantity you need follows from them. The half-life is ln(2) over the rate. The area "
    "under the curve measures the total drug exposure; it is the initial concentration divided by the "
    "rate. In a good conceptual model, a few parameters carry a real, interpretable meaning.")

build_chapter(4, "The conceptual model: First-order elimination", figure="The elimination curve",
              info=info, viz=viz, practice=practice, interp=interp, task="t4", locked_by="t3")
