_intro_txt = (
  "Tokens are now <b>vectors</b> whose closeness reflects meaning. Attention is the mechanism that "
  "lets those vectors <b>interact</b>: every token forms a query and compares it to the keys of all "
  "other tokens, then mixes their values by how relevant they are. This operation is the defining "
  "component of the <b>transformer</b> and therefore of every modern large language model" + cite(3) + ".")

info = concept_box(_intro_txt, [_nbL(r"$\mathrm{weights}=\mathrm{softmax}\!\left(\dfrac{q\cdot K^{\top}}{\sqrt{d}}\right)$",
                                     r"$\mathrm{Gewichte}=\mathrm{softmax}\!\left(\dfrac{q\cdot K^{\top}}{\sqrt{d}}\right)$"),
                                _nbL(r"$\mathrm{output}=\mathrm{weights}\cdot V$", r"$\mathrm{Ausgabe}=\mathrm{Gewichte}\cdot V$")],
    variables=[("q", "the query vector (what a token looks for)"),
               ("K", "keys of all tokens"), ("V", "values of all tokens"),
               ("d", "key dimension (scales the scores)")],
    function="A token's query is compared to every key; softmax turns the scores into weights that sum to 1; "
             "the output mixes the values accordingly.")

def render(qx=0.25, qy=0.85):
    words = ["cat", "sat", "on", "mat"]
    K = np.array([[0.2, 0.9], [0.6, 0.5], [0.1, 0.2], [0.3, 0.8]]); V = np.array([1., 2., 3., 4.])
    weights = softmax(K@np.array([qx, qy])/np.sqrt(2))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(words, weights, color="#2c6e91"); ax.set_ylim(0, 1); ax.set_ylabel("attention weight")
    return with_numbers(fig, [(_nbL("output", "Ausgabe"), fnum(float(weights@V)))])

viz = [viz_intro_box("",
        "Four tokens each carry a fixed two-dimensional <b>key</b>. The two sliders set the <b>query</b> "
        "vector, and the bar chart shows the resulting attention weight on each token together with the "
        "mixed output value below the picture. Move the query around and watch the weight shift toward "
        "whichever token's key it most resembles; because the weights come from a softmax they always "
        "stay positive and add up to 1, so paying more attention to one token necessarily means paying "
        "less to the others.")]
viz += slider_plot(render, {"qx": FloatSlider(value=0.25, min=0, max=1, step=0.05, description="qx"),
                            "qy": FloatSlider(value=0.85, min=0, max=1, step=0.05, description="qy")})

def _check_t5(ns):          # R5: own name (the reading window's check is found by its name)
    f = ns.get("my_softmax")
    if not callable(f): return False, "Define a function called <code>my_softmax</code>."
    out = f([1.0, 2.0, 4.0])
    if out is None or out is ...: return False, _shape(out, "probabilities")
    out = np.asarray(out, dtype=float)
    if out.shape != (3,):
        return False, "Return one probability per score: three scores in, three numbers out."
    z = np.array([1.0, 2.0, 4.0]); e = np.exp(z); s = float(np.sum(out))
    if np.allclose(out, e / e.sum()):
        two = np.asarray(f([0.0, 0.0]), dtype=float)
        if two.shape == (2,) and np.allclose(two, 0.5): return True, ""
        return False, "Two equal scores have to give 0.5 each. Compute with the length of z, not with a fixed number."
    if np.allclose(out, z):
        return False, "You're still returning the scores unchanged. Exponentiate them first with np.exp."
    # 27.12.2026: z / z.sum() used to pass (≥ 0, sums to 1, the largest stays the largest)
    if np.allclose(out, z / z.sum()):
        return False, "You divide the scores by their sum. That sums to 1, but the np.exp is missing: with negative scores it would go wrong."
    if np.allclose(out, e) or np.allclose(out, np.exp(z - z.max())):
        return False, "Good, the values are positive, but they must also sum to 1. Divide each by their total."
    if np.allclose(out, e / len(z)):
        return False, "You divide by the number of scores. Divide by the sum of all exponentials."
    if np.allclose(out, np.exp(-z) / np.exp(-z).sum()):
        return False, "It is upside down: the largest score has to get the largest probability. Leave out the minus sign."
    if np.any(out < 0):
        return False, "Probabilities can't be negative. Exponentiate before normalising."
    if not np.isclose(s, 1.0):
        return False, "The probabilities must sum to 1, yours sum to %s. Divide by the sum of all exponentials." % fnum(s)
    return False, "Your values sum to 1, but they are not the softmax. First np.exp of every score, then divide by the sum of these."


practice = [
  # R5 (23.11.2026): the exercise is a coding task of its own (t5) — checked in Lab, with pruefe("t5") and in the
  # reading window (Pyodide, the same check); it counts on the coding lane and locks no chapter (was editable_exercise)
  code_fold("def my_softmax(z):\n    z = np.asarray(z, float)\n    return z\n",
            _check_t5, task="t5", title="💻  Write it in code",
            task_text=(
                 taskline("Complete my_softmax(z) so that it turns a vector of scores into a probability "
                          "distribution.") +
                 formula_line(r"$\mathrm{softmax}(z)_i=\dfrac{e^{z_i}}{\sum_j e^{z_j}}$", color="#7a4a4a") +
                 "In words: exponentiate every score with np.exp so all values become positive, then "
                 "divide each one by the sum of them all so the whole vector adds up to 1. One practical "
                 "tip for numerical stability is to subtract the largest score from every element first, "
                 "writing z - z.max(); this leaves the result unchanged but stops np.exp from overflowing "
                 "on large inputs."),
            solution="def my_softmax(z):\n    z = np.asarray(z, dtype=float)\n    z = z - z.max()\n    e = np.exp(z)\n    return e / e.sum()")]

interp = interpretation_box(
    "The bars are the <b>attention weights</b>, showing how much the query 'looks at' each token. They always sum to "
    "1, because they come from the <b>softmax</b>, which you write yourself in the exercise below. A query near a token's key puts most "
    "weight there. Stacking many such attention operations is the core mechanism of every transformer/LLM.")

build_chapter(10, "Attention: The heart of the transformer", figure="Attention weights",
              info=info, viz=viz, practice=practice, interp=interp, task="t5")   # R5: the chapter carries its coding task (timeline mark, reader)
