# n2 (28.12.2026, Sase: "Ja, kurz bauen") — the application: a membrane or a cell layer as R and C in parallel.
# Not part of the lecture script. English and German side by side with _nbL; check sentences and code in de.txt.
_intro = (
  _nbL("To a first approximation, a cell membrane acts like a resistor and a capacitor in parallel",
       "Eine Zellmembran verhält sich in erster Näherung wie ein Widerstand und ein Kondensator, die parallel geschaltet sind")
  + cite(5) + _nbL(". Ions pass through channels, which gives the resistance R. The lipid bilayer separates charges, which gives "
       "the capacitance C. In neurons it was measured as 0.9 µF/cm²",
       ". Ionen treten durch Kanäle hindurch, das ergibt den Widerstand R. Die Lipiddoppelschicht trennt Ladungen, das ergibt "
       "die Kapazität C. An Nervenzellen wurden dafür 0,9 µF/cm² gemessen")
  + cite(6) + _nbL(". A whole layer of cells can be described in the same way. Before a drug is tested on a model of the "
       "intestinal wall, the resistance shows whether the layer is tight",
       ". Eine ganze Zellschicht lässt sich ebenso beschreiben. Bevor ein Arzneistoff an einem Modell der "
       "Darmwand geprüft wird, zeigt der Widerstand, ob die Schicht dicht ist")
  + cite(8) + _nbL(". For the skin, R and C are measured to follow how its permeability changes",
                   ". Bei der Haut misst man R und C, um Änderungen der Durchlässigkeit zu verfolgen")
  + cite(9) + "." + _nbL("<br><br>With an alternating current the voltage lags behind the current. In a parallel circuit the reciprocals add: ",
                   "<br><br>Bei Wechselstrom läuft die Spannung dem Strom nach. In der Parallelschaltung addieren sich die Kehrwerte: ")
  + imath(r"1/Z=1/R+i\,\omega C") + _nbL(". Solved for Z, this is one complex number for each frequency.",
                   ". Nach Z aufgelöst ist das eine komplexe Zahl für jede Frequenz."))

info = concept_box(_intro,
    [r"$Z = \frac{R}{1+i\,\omega R C}$", r"$f_c = \frac{1}{2\pi R C}$"],
    variables=[("Z", _nbL("impedance: voltage divided by current", "Impedanz: Spannung durch Strom")),
               ("R", _nbL("resistance times area, in Ω·cm²", "Widerstand mal Fläche, in Ω·cm²")),
               ("C", _nbL("capacitance per area, in F/cm²", "Kapazität pro Fläche, in F/cm²")),
               ("ω", _nbL("angular frequency, ω = 2πf", "Kreisfrequenz, ω = 2πf")),
               ("f<sub>c</sub>", _nbL("corner frequency: there ωRC = 1", "Grenzfrequenz: dort ist ωRC = 1"))],
    function=_nbL("|Z| is the ratio of the amplitudes of voltage and current; the argument φ is the phase shift between them.",
                  "|Z| ist das Verhältnis der Amplituden von Spannung und Strom, das Argument φ die Phasenverschiebung zwischen ihnen."))

def _z08(lf, R):
    return R / (1 + 1j * 2*np.pi * 10.0**lf * R * 1e-6)          # C = 1 µF/cm²

def _render_c08(lf=2.0, R=1000):
    # FIXED frame: R runs to 1500, so the half circle reaches 1500 on Re and −750 on Im.
    z = _z08(lf, R)
    fig, ax = fixed_canvas(figsize=(7.0, 4.6), left=.13, right=.97, top=.97, bottom=.14)
    argand_axes(ax, lim=1000)
    ax.set_xlim(-150, 1650); ax.set_ylim(-900, 200)
    ax.set_xticks([0, 500, 1000, 1500]); ax.set_yticks([-750, -500, -250, 0])
    ax.set_xlabel("Re(Z) in Ω·cm²"); ax.set_ylabel("Im(Z) in Ω·cm²")
    t = np.linspace(0, np.pi, 120)
    ax.plot(R/2 + R/2*np.cos(t), -R/2*np.sin(t), color=PAL["aux"], lw=1.6, ls="--")
    ax.plot([R/2], [-R/2], "o", color=PAL["aux"], ms=6)
    ax.text(R/2, -R/2 - 85, _nbL("corner frequency", "Grenzfrequenz"), color=PAL["aux"], fontsize=12, ha="center", va="center")
    ax.plot([0, z.real], [0, z.imag], color=PAL["z"], lw=2.6, zorder=3)
    ax.plot([z.real], [z.imag], "o", color=PAL["z"], ms=10, zorder=4)
    return fig

def _read_c08(lf=2.0, R=1000):
    z = _z08(lf, R); f = 10.0**lf
    return readout([("f", ("%.0f Hz" if f >= 10 else "%.1f Hz") % f), (_nbL("corner frequency", "Grenzfrequenz"), "%.0f Hz" % (1e6/(2*np.pi*R)))],
                   [("Z", zs(z, 0) + " Ω·cm²")],
                   [("|Z|", "%.0f Ω·cm²" % abs(z)), ("φ", "%.3f rad = %.1f°" % (np.angle(z), np.degrees(np.angle(z))))])

viz = [viz_intro_box("", _nbL(
    "The arrow is the impedance Z of a cell layer with C = 1 µF/cm² (a rounded value). Raise the frequency f, which is set as a "
    "power of ten in Hz: the tip of the arrow moves along the half circle, the arrow becomes shorter and turns to −90°. At low frequency almost "
    "only R remains. Then lower <b>R</b>, as when gaps open between the cells: the half circle shrinks, and the corner "
    "frequency rises. The values are calculated, not measured.",
    "Der Pfeil ist die Impedanz Z einer Zellschicht mit C = 1 µF/cm² (gerundeter Wert). Erhöhe die Frequenz f, eingestellt als "
    "Zehnerpotenz in Hz: Die Spitze des Pfeils wandert auf dem Halbkreis, der Pfeil wird kürzer und dreht sich bis −90°. Bei niedriger Frequenz bleibt fast "
    "nur R übrig. Verringere dann <b>R</b>, wie wenn sich Lücken zwischen den Zellen öffnen: Der Halbkreis wird kleiner, und die "
    "Grenzfrequenz steigt. Die Werte sind berechnet, nicht gemessen."))]
viz += slider_plot(_render_c08, {"lf": FloatSlider(value=2.0, min=0, max=5, step=0.1, description="log₁₀ f"),
                                 "R": IntSlider(value=1000, min=200, max=1500, step=50, description="R")},
                   readout_fn=_read_c08, plan="cx8")

_rm = TV["rm"]
on_reseed(lambda: globals().update(_rm=TV["rm"]))

def _ans_t8(v):
    if abs(v["re"] - _rm/2) > tol():
        return False, "The real part is not right. Multiply numerator and denominator by 1 − i."
    if abs(v["im"] + _rm/2) > tol():
        return False, "The real part is right, the imaginary part is not. Check its size and its sign."
    if abs((v["phi"] + 45 + 180) % 360 - 180) > 0.5:
        return False, "Z is right, the angle is not. In which quadrant does Z lie?"
    return True, "Correct. At the corner frequency the voltage lags behind the current by 45°."

practice = [
  personal(lambda: exercise_box("", taskline(_nbL("<b>Calculate the impedance at the corner frequency.</b>",
                                                  "<b>Berechne die Impedanz bei der Grenzfrequenz.</b>"))
      + formula_line(r"$Z = \frac{R}{1+i}$")
      + "<div>" + _nbL("A cell layer has the resistance <b>R = %d Ω·cm²</b>. At the corner frequency ωRC = 1. Give the real part and the "
                       "imaginary part of Z in Ω·cm² and the angle φ <b>in degrees</b>.",
                       "Eine Zellschicht hat den Widerstand <b>R = %d Ω·cm²</b>. Bei der Grenzfrequenz ist ωRC = 1. Gib den Realteil und den "
                       "Imaginärteil von Z in Ω·cm² und den Winkel φ <b>in Grad</b> an.") % _rm + "</div>")),
  numeric_answer([("re", "Re(Z) ="), ("im", "Im(Z) ="), ("phi", "φ [°] =")], _ans_t8, task="t8", columns=3,
                 answer=lambda: {"re": _rm/2, "im": -_rm/2, "phi": (-45.0, 0.5, 360.0)},
                 wrong=lambda: [
                   ("re", _rm, "That is R itself. Dividing by 1 + i changes the real part too: multiply numerator and denominator by 1 − i."),
                   ("re", _rm / np.sqrt(2), "That is the modulus |Z|. The question here is the real part."),
                   ("re", _rm * 2, "You multiplied by 2. (1 + i)(1 − i) = 2 is in the denominator."),
                   ("im", _rm / 2, "The sign is wrong. You multiply by the conjugate 1 − i, so the imaginary part becomes negative."),
                   ("im", -_rm, "The 2 is missing. (1 + i)(1 − i) = 2 divides both parts."),
                   ("im", _rm, "The 2 in the denominator is missing, and the sign is wrong: the conjugate is 1 − i."),
                   ("phi", 45.0, "The size is right, the sign is not. Z lies below the real axis."),
                   ("phi", -np.pi/4, "That is in radians. Here the angle is given in degrees: π are 180°."),
                   ("phi", 135.0, "The real part of Z is positive. No π is added here."),
                 ]),
  hint_steps("t8", lambda: [
    "This is a division as in chapter 5. The denominator is 1 + i, so its conjugate is 1 − i. Multiply numerator and denominator by it: "
    "the denominator becomes a real number.",
    "The numerator becomes %d·(1 − i), the denominator (1 + i)(1 − i) = 1 + 1 = 2. Divide both parts by it. "
    "For the angle, compare the two parts: they have the same size, the real part is positive and the imaginary part is negative." % _rm,
  ], forbid=lambda: (_rm/2, -45.0)),
  code_fold("import numpy as np\n\n"
            "def impedance(f, R, C):\n"
            "    # f in Hz, R in ohm*cm**2,\n    # C in F/cm**2\n"
            "    ...\n",
            lambda g: _check_t8(g), task="t8", locked_by="t7",
            task_text=('Write a function <code>impedance(f, R, C)</code> that returns the impedance of a resistor and a capacitor in parallel as one complex number. '
                       'f is the frequency in Hz, not the angular frequency. '
                       'Example: <code>impedance(0, 500, 1e-6)</code> → <code>(500+0j)</code>.'),
            solution="import numpy as np\n\n"
                     "def impedance(f, R, C):\n"
                     "    w = 2 * np.pi * f\n"
                     "    return R / (1 + 1j * w * R * C)\n"),
]

def _check_t8(g):
    f = g.get("impedance")
    if not callable(f):
        return False, "Define a function called impedance(f, R, C)."
    for hz, R, C in ((100.0, 1000.0, 1e-6), (2000.0, 300.0, 1e-6), (1.0, 5000.0, 2e-6)):
        try:
            out = f(hz, R, C)
        except Exception as e:
            return False, "impedance raised %r." % (e,)
        bad = _shape(out, "impedance", 0)
        if bad:
            return False, bad
        out = complex(out); w = 2*np.pi*hz; z = R / (1 + 1j*w*R*C)
        if abs(out - z) < 1e-6 * R:
            continue
        near = lambda x: abs(out - x) < 1e-6 * R
        if near(R / (1 + 1j*hz*R*C)):
            return False, "You use f as the angular frequency. The formula needs ω = 2πf."
        if near(z.conjugate()):
            return False, "The size is right, the sign of the imaginary part is not. The denominator is 1 + iωRC."
        if near(abs(z)):
            return False, "That is only the modulus |Z|. Return the complex number itself."
        if near(1/z):
            return False, "That is 1/Z. Form the reciprocal."
        if near(R + 1/(1j*w*C)):
            return False, "You connected R and C in series. In a parallel circuit the reciprocals add."
        if near(R / (1 + w*R*C)):
            return False, "The i is missing in the denominator."
        return False, "Not yet for f = %g Hz, R = %g and C = %g. Work out ω first, then the denominator 1 + iωRC." % (hz, R, C)
    try:
        if abs(complex(f(0, 500, 1e-6)) - 500) > 1e-9:
            return False, "For f = 0 the result has to be R."
    except ZeroDivisionError:
        return False, "For f = 0 you divide by zero. Use the form R / (1 + iωRC)."
    return True, "Correct: one complex number for each frequency, and at f = 0 only R remains."

interp = interpretation_box(_nbL(
  "One complex number holds two measured values: the ratio of the amplitudes and the phase shift. If R falls while C stays the same, "
  "the cell layer has become leaky.",
  "Eine komplexe Zahl fasst zwei Messwerte zusammen: das Verhältnis der Amplituden und die Phasenverschiebung. Sinkt R bei "
  "gleichem C, ist die Zellschicht undicht geworden."))

warn = warn_box(
  _nbL("<b>The circuit is a simplification.</b> In a measurement the resistance of the medium and the capacitance of the electrodes are added",
       "<b>Die Schaltung ist eine Vereinfachung.</b> Bei einer Messung kommen der Widerstand des Mediums und die Kapazität der Elektroden hinzu")
  + cite(8) + _nbL(". For the skin an effective capacitance is given", ". Für die Haut gibt man eine effektive Kapazität an") + cite(9) + ".")

build_chapter(8, _nbL("Application: The impedance of a membrane", "Anwendung: Die Impedanz einer Membran"),
              figure=_nbL("Z on the half circle", "Z auf dem Halbkreis"), info=info, viz=viz, practice=practice,
              interp=interp, body=[warn], locked_by="t7", task="t8")
