_intro_txt = (
  "We now have a line with two parameters, but nothing yet tells us whether a particular choice of "
  "<b><i>w</i></b> and <b><i>b</i></b> is good or bad. The missing piece is a <b>loss</b>, a single "
  "number measuring how wrong the model's predictions are. The <b>mean squared error</b> is the "
  "classic choice for regression, because squaring punishes large mistakes and gives a smooth, "
  "bowl-shaped surface that is easy to minimise" + cite(5, 6) + ".")

info = concept_box(_intro_txt, r"$\mathrm{MSE} = \frac{1}{n}\sum_i (y_i-\hat{y}_i)^2$",
    variables=[("MSE", "mean squared error (the loss)"), ("n", "number of data points"),
               ("y&#7522;", "true value of point i"), ("&#375;&#7522;", "predicted value of point i")],
    function="An " + imath(r"\mathrm{MSE}=0", color="#243b53") + " is a perfect fit, and large errors are punished quadratically.")

def render(w=0.5, b=1.0):
    pred = w*xd + b
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(xd, yd, color="#2c6e91", label="data")
    ax.plot(xd, pred, color="#b5482e", lw=2.5, label="your line")
    # R5 (22.11.2026): FIXED AXES (tests/test_fixed.py) — the frame no longer follows the data while you drag
    ax.set_xlim(-0.5, 10.5); ax.set_ylim(-10, 55)
    ax.legend(loc="upper left"); ax.grid(alpha=.3); ax.set_xlabel("x"); ax.set_ylabel("y")
    return with_numbers(fig, [("MSE", fnum(mse(yd, pred)))])

viz = [viz_intro_box("",
        "The blue points are a fixed data set and the red line is your current model " +
        imath(r"\hat{y}=w\,x+b", color="#6b4a5e") + ". Below the picture stands the mean squared error (MSE), the "
        "average of the squared vertical gaps between each point and the line. Move the slope slider "
        "and watch that number shrink as the line settles onto the points and grow as it moves away; "
        "try " + imath("w=0.5", color="#6b4a5e") + ", " + imath("w=1.5", color="#6b4a5e") + " and " +
        imath("w=2.3", color="#6b4a5e") + " to bracket the lowest value, and nudge <b><i>b</i></b> to "
        "see how the intercept changes the fit as well.")]
viz += slider_plot(render, {"w": FloatSlider(value=0.5, min=-1, max=5, step=0.1, description="w"),
                            "b": FloatSlider(value=1.0, min=-5, max=5, step=0.5, description="b")})

def _check_t1(ns):          # R5: own name (the reading window's check is found by its name)
    f = ns.get("my_mse")
    if not callable(f): return False, "Define a function called <code>my_mse</code>."
    a = f([1, 2, 3], [1, 2, 3])          # identical → 0
    bad = _shape(a, "mean squared error")
    if bad: return False, bad
    b = f([0, 0, 6], [1, 2, 1])          # errors −1, −2, 5 → squares 1, 4, 25 → mean 10
    if np.isclose(a, 0.0) and np.isclose(b, 10.0):
        return True, ""
    if a == 0.0 and b == 0.0:
        return False, "You're still returning the placeholder. Now actually combine y_true and y_pred."
    if not np.isclose(a, 0.0):
        return False, "Identical inputs should give 0: subtract y_pred from y_true before anything else."
    if np.isclose(b, 30.0):
        return False, "You summed the squared errors but didn't average them. Divide by the number of points."
    if np.isclose(b, 8.0 / 3):
        return False, "You average the sizes of the errors. Square each error instead."
    if np.isclose(abs(b), 2.0 / 3) or np.isclose(b, 4.0 / 9) or np.isclose(b, 4.0):
        return False, "Errors up and down cancel. Square each one before you average, not afterwards."
    if np.isclose(b, np.sqrt(10.0)):
        return False, "You took a square root at the end. The MSE is the mean of the squares itself."
    return False, "For my_mse([0, 0, 6], [1, 2, 1]) you get %s. Square the errors, then take the mean." % fnum(b)


practice = [
  # R5 (23.11.2026): the exercise is a coding task of its own (t1) — checked in Lab, with pruefe("t1") and in the
  # reading window (Pyodide, the same check); it counts on the coding lane and locks no chapter (was editable_exercise)
  code_fold("def my_mse(y_true, y_pred):\n"
    "    y_true = np.asarray(y_true)\n    y_pred = np.asarray(y_pred)\n"
    "    return 0.0\n",
            _check_t1, task="t1", title="💻  Write it in code",
            task_text=(
                 taskline("Complete the function my_mse(y_true, y_pred) so that it returns the mean squared error.") +
                 formula_line(r"$\mathrm{MSE}=\frac{1}{n}\sum_i (y_i-\hat{y}_i)^2$", color="#7a4a4a") +
                 "Work in three small steps: first subtract the predictions from the true values to get "
                 "the error of every point, then square those errors so that over- and under-estimates "
                 "both count and large gaps count more, and finally take the mean over all points. Both "
                 "inputs are already numpy arrays, so writing y_true - y_pred subtracts them element by "
                 "element and np.mean(...) averages the result in a single call."),
            solution="def my_mse(y_true, y_pred):\n"
    "    y_true = np.asarray(y_true); y_pred = np.asarray(y_pred)\n"
    "    return float(np.mean((y_true - y_pred)**2))")]

interp = interpretation_box(
    "The loss is a <b>bowl</b> with one lowest point, the best <b><i>w</i></b>. Guessing by hand means "
    "walking along this bowl; in the next section the model finds the bottom automatically. "
    "That bottom is what 'a trained model' means.")

build_chapter(3, "Measuring error: The loss", figure="The loss of your line", info=info, viz=viz, practice=practice, interp=interp, task="t1")   # R5: the chapter carries its coding task (timeline mark, reader)
