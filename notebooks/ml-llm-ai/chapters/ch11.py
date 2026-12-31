# R7 (23.11.2026): kurze Tabellen-/Regler-Wörter direkt mit _nbL (wie modeling/chapters/byod_m.py) — ein Paar in de.txt
# würde auch gleichlautende Schlüssel ("answers" in _setup.py, Regler-Namen) übersetzen. (behauptete bisher: Englisch)
info = note_box(
  "The models so far worked on numbers, yet language models must read text. The bridge is to turn "
  "text into <b>tokens</b> (integer ids) and then into <b>embeddings</b> (vectors), so that similar "
  "meanings become <b>nearby vectors</b>, with closeness measured by <b>cosine similarity</b>. These "
  "learned word vectors are what let a network handle meaning" + cite(7) + "; real LLMs use the same "
  "idea but with hundreds to thousands of dimensions instead of the two used here.")

def render(sentence="the cat sat on the mat"):
    vocab = {"the": [0.9, 0.1], "a": [0.85, 0.15], "cat": [0.2, 0.9], "dog": [0.25, 0.85],
             "sat": [0.6, 0.5], "ran": [0.62, 0.55], "on": [0.1, 0.2], "mat": [0.3, 0.8]}
    tokens = sentence.lower().split()
    fig, ax = plt.subplots(figsize=(6, 6))
    side = {"the": (-9, -16), "a": (-9, 6), "sat": (8, -14), "ran": (8, 5), "cat": (-8, 8), "mat": (9, -8)}      # n2: no word on another
    for wd, (x, y) in vocab.items():
        ax.scatter(x, y, color="#2c6e91"); ax.annotate(wd, (x, y), color=PLOT_INK, xytext=side.get(wd, (8, -3)), textcoords="offset points")
    for t in tokens:
        if t in vocab:
            x, y = vocab[t]; ax.scatter(x, y, color="#b5482e", s=90)
    ids = [list(vocab).index(t) if t in vocab else -1 for t in tokens]
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_xlabel("dim 1"); ax.set_ylabel("dim 2"); ax.grid(alpha=.3)
    return with_numbers(fig, [(_nbL("token ids", "Token-IDs"), ", ".join(str(i) for i in ids))])

viz = [viz_intro_box("",
        "Pick a sentence from the dropdown. It is split into <b>tokens</b> (individual words), and each "
        "token is looked up in a tiny two-dimensional vocabulary of toy word vectors, which is drawn as "
        "a scatter of points. The words of your chosen sentence are highlighted in red, and their integer token ids stand below the picture. Notice how words with a similar role, such as <i>cat</i> and "
        "<i>dog</i> or <i>the</i> and <i>a</i>, sit close together, which previews how real embeddings "
        "place related words near one another.")]
viz += slider_plot(render, {"sentence": Dropdown(
    options=["the cat sat on the mat", "a dog ran", "the dog on the mat", "a cat sat"],
    value="the cat sat on the mat", description=_nbL("sentence", "Satz"))})

def _check_t4(ns):          # R5: own name (the reading window's check is found by its name)
    f = ns.get("cosine")
    if not callable(f): return False, "Define a function called <code>cosine</code>."
    par = f([1, 0], [1, 0])              # 1
    bad = _shape(par, "cosine")
    if bad: return False, bad
    perp = float(f([1, 0], [0, 1]))      # 0
    c = float(f([3, 4], [4, 3]))         # dot 24, both norms 5 → 0.96
    scal = float(f([1, 1], [2, 2]))      # 1 (same direction, different length)
    if np.isclose(par, 1.0) and np.isclose(perp, 0.0) and np.isclose(c, 0.96) and np.isclose(scal, 1.0):
        return True, ""
    if par == 0.0 and perp == 0.0 and c == 0.0:
        return False, "You're still returning the placeholder. Compute the dot product of a and b first."
    if np.isclose(c, 24.0):
        return False, "You have the dot product but not the normalisation. Divide by (‖a‖·‖b‖)."
    if np.isclose(c, 4.8):
        return False, "You divide by one length only. Both vectors have a length, so divide by both."
    if np.isclose(c, 2.4):
        return False, "You add the two lengths. In the denominator they are multiplied."
    if np.isclose(c, 24.0 / 625):
        return False, "You divide by the squared lengths. The norm already contains the square root."
    if np.isclose(c, np.arccos(0.96)):
        return False, "That is the angle itself. The exercise asks for its cosine, so leave the arccos out."
    if np.isclose(c, np.sqrt(2.0)):
        return False, "That is the distance between the two points. The cosine starts from the dot product a @ b."
    if not np.isclose(perp, 0.0):
        return False, "Perpendicular vectors must give 0. Use the dot product a·b in the numerator."
    return False, "For cosine([3, 4], [4, 3]) you get %s. Divide a·b by the product of the two norms." % fnum(c)


practice = [
  # R5 (23.11.2026): the exercise is a coding task of its own (t4) — checked in Lab, with pruefe("t4") and in the
  # reading window (Pyodide, the same check); it counts on the coding lane and locks no chapter (was editable_exercise)
  code_fold("def cosine(a, b):\n    a = np.asarray(a, float)\n    b = np.asarray(b, float)\n    return 0.0\n",
            _check_t4, task="t4", title="💻  Write it in code",
            task_text=(
                 taskline("Complete cosine(a, b) so that it returns the cosine of the angle between two vectors.") +
                 formula_line(r"$\cos\theta=\dfrac{a\cdot b}{\|a\|\,\|b\|}$", color="#7a4a4a") +
                 "Build it from three pieces: the dot product of the two vectors, written a @ b, in the "
                 "numerator, and each vector's length (its norm) via np.linalg.norm(...) multiplied "
                 "together in the denominator. The result is 1 when the vectors point the same way, 0 when they are perpendicular and −1 when they point in opposite directions, and it ignores their lengths, which is exactly why it "
                 "measures similarity of meaning rather than magnitude."),
            solution="def cosine(a, b):\n    a = np.asarray(a, dtype=float); b = np.asarray(b, dtype=float)\n"
    "    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))")]

interp = interpretation_box(
    "Each word is a point (vector); words with a similar role sit close together (<b>cat/dog</b>, "
    "<b>the/a</b>). Red points are the tokens of your sentence. <b>Cosine similarity</b> (the exercise) is "
    "exactly how we measure that closeness. LLMs use the same idea with hundreds to thousands of learned dimensions.")

build_chapter(9, "From words to vectors: Tokenisation & embeddings", figure="Words as vectors",
              info=info, viz=viz, practice=practice, interp=interp, task="t4")   # R5: the chapter carries its coding task (timeline mark, reader)
