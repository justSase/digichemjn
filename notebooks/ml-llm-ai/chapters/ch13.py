# R7 (23.11.2026): kurze Tabellen-/Regler-Wörter direkt mit _nbL (wie modeling/chapters/byod_m.py) — ein Paar in de.txt
# würde auch gleichlautende Schlüssel ("answers" in _setup.py, Regler-Namen) übersetzen. (behauptete bisher: Englisch)
info = note_box(
  "Attention and embeddings gave a model a way to relate tokens; a language model puts these to work "
  "by predicting the <b>next token</b>" + cite(9) + ". Our tiny <b>bigram</b> model learns, for each "
  "word, the distribution over the next word. <b>Temperature</b> then reshapes that distribution "
  "before sampling: low values are safe and repetitive, high values are creative and erratic" +
  cite(10) + ".")

def render(temperature=1.0, start="the"):
    r = np.random.default_rng(0); out = [start]; cur = start
    for _ in range(12):
        probs = softmax(np.log(BG[bg_idx[cur]].astype(float))/max(temperature, 1e-6))
        cur = bg_vocab[r.choice(len(bg_vocab), p=probs)]; out.append(cur)
    probs = softmax(np.log(BG[bg_idx[start]].astype(float))/max(temperature, 1e-6))
    order = np.argsort(probs)[::-1][:6]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([bg_vocab[i] for i in order], probs[order], color="#2c6e91")
    ax.set_xlabel(" ".join(out), labelpad=10)          # n2: the sentence under the chart (on the phone it lay on the axis numbers)
    # R5 (22.11.2026): FIXED AXES (tests/test_fixed.py) — the frame no longer follows the data while you drag
    ax.set_ylim(0, 1.0)
    ax.set_ylabel(_nbL("probability", "Wahrscheinlichkeit"))
    return fig

viz = [viz_intro_box("",
        "Choose a starting word and a <b>temperature</b>, and the bigram model samples a short "
        "continuation one word at a time; the bar chart shows the probability it assigns to each "
        "possible next word and below it stands the sentence it generated. Temperature rescales those "
        "probabilities before sampling: a low value such as " + imath("T=0.2", color="#6b4a5e") + " makes "
        "the single most likely word dominate, so the text is safe but repetitive, while a high value "
        "such as " + imath("T=2.0", color="#6b4a5e") + " flattens the distribution, so rarer words get "
        "chosen and the text becomes more varied but more erratic.")]
viz += slider_plot(render, {
    "temperature": FloatSlider(value=1.0, min=0.1, max=2.5, step=0.1, description="T"),
    "start": Dropdown(options=sorted(set("the a cat dog sat ran on mat to .".split())), value="the", description=_nbL("start", "Startwort"))})

def _check_t6(ns):          # R5: own name (the reading window's check is found by its name)
    f = ns.get("apply_temperature")
    if not callable(f): return False, "Define a function called <code>apply_temperature</code>."
    lo = f([1.0, 5.0], 0.5)                             # low T → peaked on the larger logit
    if lo is None or lo is ...: return False, _shape(lo, "probabilities")
    lo = np.asarray(lo, dtype=float)
    hi = np.asarray(f([1.0, 5.0], 5.0), dtype=float)    # high T → flatter
    if lo.shape != (2,) or hi.shape != (2,):
        return False, "Return one probability per logit: two logits in, two numbers out."
    # R5: compared with the ready-made helper itself — so the check names softmax, and the reading window (Pyodide)
    # gets its definition too (the exercise's own code calls it)
    z = np.array([1.0, 5.0])
    if np.allclose(lo, softmax(z / 0.5)) and np.allclose(hi, softmax(z / 5.0)):
        return True, ""
    if np.allclose(lo, hi):
        return False, "T has no effect yet because you're ignoring it. Scale the logits by T before the softmax."
    if np.allclose(lo, softmax(z * 0.5)) and np.allclose(hi, softmax(z * 5.0)):
        return False, "It's the wrong way round: <i>lower</i> T should sharpen the peak. Divide by T, don't multiply."
    if np.allclose(lo, z / 0.5):
        return False, "The scaling is right, the softmax is missing. Pass the scaled logits to softmax."
    if np.allclose(lo, softmax(z) / 0.5):
        return False, "You divide after the softmax. Scale the logits first, then apply softmax."
    if not np.isclose(lo.sum(), 1.0):
        return False, "The output should still sum to 1, so apply softmax after scaling by T."
    return False, "For the logits 1 and 5 with T = 0.5 your top choice gets %s. Divide the logits by T, then softmax." % fnum(float(lo.max()))


practice = [
  # R5 (23.11.2026): the exercise is a coding task of its own (t6) — checked in Lab, with pruefe("t6") and in the
  # reading window (Pyodide, the same check); it counts on the coding lane and locks no chapter (was editable_exercise)
  code_fold("def apply_temperature(logits, T):\n    logits = np.asarray(logits)\n"
    "    return softmax(logits)\n",
            _check_t6, task="t6", title="💻  Write it in code",
            task_text=(
                 taskline("Complete apply_temperature(logits, T) so that it rescales the scores by the "
                          "temperature and then normalises them into probabilities.") +
                 formula_line(r"$\mathrm{softmax}(\mathrm{logits}/T)$", color="#7a4a4a") +
                 "It is just two steps: divide the whole logits array by T, then pass the result to the "
                 "ready-made softmax helper. It helps to see why dividing works: a small T makes the "
                 "scaled scores larger and more spread out, so softmax sharpens onto the top choice, "
                 "whereas a large T shrinks the differences, so the distribution flattens toward uniform."),
            solution="def apply_temperature(logits, T):\n    logits = np.asarray(logits, dtype=float)\n    return softmax(logits / max(T, 1e-6))")]

interp = interpretation_box(
    "The bars show the next-word distribution. <b>Low temperature</b> spikes on the single most likely word "
    "(predictable text); <b>high temperature</b> flattens the bars, so rarer words get sampled (creative but "
    "more error-prone), which is exactly what <code>apply_temperature</code> from the exercise below does by dividing the logits by <b><i>T</i></b>. "
    "This one knob trades safety for creativity in real LLMs too.")

build_chapter(11, "A tiny language model: Next-token prediction & temperature", figure="Sampling the next word",
              info=info, viz=viz, practice=practice, interp=interp, task="t6")   # R5: the chapter carries its coding task (timeline mark, reader)
