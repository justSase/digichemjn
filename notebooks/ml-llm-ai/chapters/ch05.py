_intro_txt = (
  "The loss forms a bowl with one lowest point, the best parameters, and until now that point was "
  "found by hand. This step lets the model find it <b>automatically</b>. <b>Gradient descent</b> "
  "repeatedly nudges each parameter a small step against the slope of the loss, and this single "
  "idea trains everything from a line to a deep neural network and the largest language models" +
  cite(1, 4) + ".")

info = concept_box(_intro_txt, r"$w \leftarrow w - \eta\,\frac{\partial \mathrm{Loss}}{\partial w}$",
    variables=[("w", "the parameter being updated"),
               ("&#951; (eta)", "learning rate, the step size"),
               ("&#8706;Loss/&#8706;w", "gradient: slope of the loss")],
    function="Repeatedly step downhill against the gradient until the loss stops falling.")

def render(learning_rate=0.02, epochs=60):
    w, b, hist = 0.0, 0.0, []
    for _ in range(int(epochs)):
        err = (w*xd + b) - yd
        w -= learning_rate*(2/xd.size)*np.sum(err*xd)
        b -= learning_rate*(2/xd.size)*np.sum(err)
        hist.append(mse(yd, w*xd + b))
        if not np.isfinite(hist[-1]) or hist[-1] > 1e12:      # diverged: stop before the numbers overflow
            break
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    # R5 (22.11.2026): FIXED AXES (tests/test_fixed.py) — the frame no longer follows the data while you drag
    # (left 0 … 10 × −10 … 40; right: all 300 steps on a log axis 1 … 1000; the loss starts at about 200 and ends at 1.5, a run that
    # diverges leaves the frame at the top; n2 27.12.2026: up to 10¹² the curve was a line at the bottom)
    ax[0].scatter(xd, yd, color="#2c6e91", s=25)
    ax[0].plot(xd, np.clip(w*xd + b, -1e3, 1e3), color="#b5482e", lw=2.5)
    ax[0].set_xlim(-0.5, 10.5); ax[0].set_ylim(-10, 40)
    ax[0].grid(alpha=.3); ax[0].set_xlabel("x"); ax[0].set_ylabel("y")
    ax[1].plot(np.arange(1, len(hist) + 1), np.clip(hist, 1, 1e4), color="#2f8f6f", lw=2)
    ax[1].set_yscale("log"); ax[1].set_xlim(0, 300); ax[1].set_ylim(1, 1e3)
    ax[1].set_xlabel(_nbL("step", "Schritt")); ax[1].set_ylabel(_nbL("loss", "Verlust"))
    ax[1].grid(alpha=.3); fig.tight_layout()
    ok = np.isfinite(hist[-1]) and hist[-1] < 1e3
    off = _nbL("diverges", "divergiert")
    return with_numbers(fig, [("w", fnum(w) if ok else off), ("b", fnum(b) if ok else off)],
                        [(_nbL("final loss", "Verlust am Ende"), fnum(hist[-1]) if ok else off)])

viz = [viz_intro_box("",
        "Training starts from " + imath("w=b=0", color="#6b4a5e") + " and repeatedly steps each "
        "parameter a little way downhill on the loss. The left plot shows the line gradually settling "
        "onto the data, while the right plot shows the loss falling with every step. The learning rate "
        "sets the size of each step and is the single most important knob in machine learning: try a "
        "tiny rate such as " + imath("0.001", color="#6b4a5e") + " and watch the loss crawl down, a "
        "moderate " + imath("0.02", color="#6b4a5e") + " that converges smoothly, and a large " +
        imath("0.5", color="#6b4a5e") + " that overshoots so far that the loss grows without bound — the training diverges; the epochs "
        "slider controls how many steps are taken in total.")]
viz += slider_plot(render, {
    "learning_rate": FloatSlider(value=0.02, min=0.001, max=0.5, step=0.001, readout_format=".3f", description=_nbL("lr", "Lernrate")),
    "epochs": IntSlider(value=60, min=10, max=300, step=10, description=_nbL("epochs", "Epochen"))})

def _check_t2(ns):          # R5: own name (the reading window's check is found by its name)
    f = ns.get("gd_step")
    if not callable(f): return False, "Define a function called <code>gd_step</code>."
    for p, g, lr in ((5.0, 2.0, 0.1), (0.5, -1.0, 0.3)):
        x = f(p, g, lr)
        bad = _shape(x, "new value")
        if bad: return False, bad
        if np.isclose(x, p - lr * g): continue
        if np.isclose(x, p):
            return False, "You're returning p unchanged. Take one step away from p."
        if g < 0 and np.isclose(x, p - lr * abs(g)):
            return False, "Keep the sign of g. With a negative gradient the step goes up."
        if np.isclose(x, p + lr * g):
            return False, "Wrong direction: you're going uphill. Move <i>against</i> the gradient, not with it."
        if np.isclose(x, p - g):
            return False, "You forgot the step size. Scale the gradient by <code>lr</code>."
        if np.isclose(abs(x), abs(lr * g)):
            return False, "That is the step alone. Return the new p: the old p minus the step."
        if np.isclose(x, p - lr):
            return False, "The gradient is missing. The step is lr times g."
        return False, "For p=%g, g=%g, lr=%g you get %s. The new p is the old p minus lr times g." % (p, g, lr, fnum(x))
    return True, ""


practice = [
  # R5 (23.11.2026): the exercise is a coding task of its own (t2) — checked in Lab, with pruefe("t2") and in the
  # reading window (Pyodide, the same check); it counts on the coding lane and locks no chapter (was editable_exercise)
  code_fold("def gd_step(p, g, lr):\n    return p\n",
            _check_t2, task="t2", title="💻  Write it in code",
            task_text=(
                 taskline("Complete gd_step(p, g, lr) so that it performs one gradient-descent update of a "
                          "single parameter.") +
                 formula_line(r"$p \leftarrow p - \mathrm{lr}\cdot g$", color="#7a4a4a") +
                 "The gradient g points in the direction that <i>increases</i> the loss, so to go "
                 "downhill you move the opposite way; scale the gradient by the step size lr and subtract "
                 "it from the current value p. The whole update is a single arithmetic expression, and "
                 "this very same line is applied to every weight when a neural network is trained."),
            solution="def gd_step(p, g, lr):\n    return p - lr * g")]

interp = interpretation_box(
    "Left: The line settling onto the data. Right: The <b>loss curve</b>, which should fall smoothly to a "
    "plateau. A tiny learning rate makes it fall too slowly; a large one makes it <b>jump around or "
    "explode</b> upward. A concrete chemistry use of exactly this fit is predicting a molecule's aqueous "
    "solubility (logS) from its lipophilicity (logP), where the fitted line captures the trend that more "
    "lipophilic compounds tend to be less soluble" + cite(8) + ". The same 'follow the downhill gradient' rule also trains every "
    "neural network, including LLMs.")

build_chapter(4, "Learning by rolling downhill (gradient descent)", figure="Gradient descent step by step",
              info=info, viz=viz, practice=practice, interp=interp, task="t2")   # R5: the chapter carries its coding task (timeline mark, reader)
