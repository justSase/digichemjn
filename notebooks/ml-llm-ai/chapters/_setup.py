
# ----- notebook-specific setup (helpers, data, models) -----
import warnings
warnings.filterwarnings("ignore")   # hide library deprecation/runtime warnings (e.g. Pyodide/threadpoolctl)

rng = np.random.default_rng(0)                      # fixed seed → reproducible (K1/K5)

def mse(y_true, y_pred):
    return float(np.mean((np.asarray(y_true) - np.asarray(y_pred))**2))

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.asarray(z, dtype=float)))

def softmax(z):
    z = np.asarray(z, dtype=float); z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z); return e / e.sum(axis=-1, keepdims=True)

# fixed synthetic data for the loss / gradient-descent chapters:  y ≈ 2.3·x + 1  (+ noise)
xd = np.linspace(0, 10, 30); yd = 2.3*xd + 1.0 + rng.normal(0, 1.5, xd.size)

# --------------------------------------------------------------------------
# Simulated demonstration dataset for the "Bring your own data" chapter.
# A synthetic aqueous-solubility set (600 molecules) whose target logS follows
# the well-known Delaney "ESOL" linear relationship between simple descriptors.
# It is CLEARLY SIMULATED (fixed seed) and for teaching only; for real work use a
# measured, licensed dataset such as ESOL / AqSolDB and cite its DOI (FAIR, K1/K5).
_rngd = np.random.default_rng(20240815)
_Nd   = 600
_logP = np.clip(_rngd.normal(2.4, 1.5, _Nd), -1.5, 6.5)          # lipophilicity
_MW   = np.clip(_rngd.normal(310, 90, _Nd), 120, 600)            # molecular weight
_TPSA = np.clip(_rngd.normal(70, 35, _Nd), 5, 180)              # polar surface area
_HBD  = _rngd.integers(0, 6,  _Nd).astype(float)                # H-bond donors
_HBA  = _rngd.integers(1, 11, _Nd).astype(float)                # H-bond acceptors
_RotB = _rngd.integers(0, 11, _Nd).astype(float)                # rotatable bonds
_AP   = np.clip(_rngd.normal(0.4, 0.2, _Nd), 0.0, 0.9)          # aromatic proportion
# Delaney ESOL-style ground truth + measurement noise
_logS = (0.16 - 0.63*_logP - 0.0062*_MW + 0.066*_RotB - 0.74*_AP
         + _rngd.normal(0, 0.5, _Nd))
demo_cols = ["logP", "MW", "TPSA", "HBD", "HBA", "RotB", "AP", "logS"]
demo_data = np.column_stack([_logP, _MW, _TPSA, _HBD, _HBA, _RotB, _AP, _logS])

# tiny bigram language model for chapter 13
corpus = ("the cat sat on the mat . the cat ran to the dog . "
          "the dog sat on the mat . a dog ran to a cat .").split()
bg_vocab = sorted(set(corpus)); bg_idx = {w: i for i, w in enumerate(bg_vocab)}
BG = np.ones((len(bg_vocab), len(bg_vocab))) * 0.1
for _a, _b in zip(corpus[:-1], corpus[1:]): BG[bg_idx[_a], bg_idx[_b]] += 1

# ----- multiple-choice quiz (defined here so the quiz section is a one-liner) -----
def MC(q, options):
    """options: list of (text, is_correct, feedback) -> a jupyterquiz question."""
    return {"question": q, "type": "multiple_choice",
            "answers": [{"answer": t, "correct": c, "feedback": f} for (t, c, f) in options]}

questions = [
 MC("In ŷ = w·x + b, b is the…",
    [("intercept", True, "Yes, b shifts the line vertically."),
     ("slope", False, "That's w."),
     ("learning rate", False, "A training knob, not part of the model."),
     ("loss", False, "The loss measures error, not the line.")]),
 MC("Training loss = 0 tells you the model…",
    [("fits the training data exactly", True, "Right, and it may still fail on new data (overfitting)."),
     ("will generalise perfectly", False, "Zero train loss can mean memorised noise."),
     ("has too few parameters", False, "That would give high loss, not zero."),
     ("was trained too briefly", False, "Zero loss means it fit the data, not that it stopped early.")]),
 MC("Too large a learning rate makes training…",
    [("diverge / oscillate", True, "Steps overshoot the minimum."),
     ("converge slowly", False, "That's a rate too small."),
     ("use fewer parameters", False, "Capacity is unrelated to the rate."),
     ("overfit faster", False, "Overfitting is about capacity, not step size.")]),
 MC("Without a non-linear activation, stacked layers…",
    [("collapse to one linear map", True, "So depth adds no power."),
     ("still fit any curve", False, "Only the non-linearity lets them bend."),
     ("stop being differentiable", False, "Linear maps are differentiable."),
     ("output probabilities", False, "That needs a sigmoid/softmax, not linearity.")]),
 MC("The sigmoid turns a score into…",
    [("a probability in (0,1)", True, "One squashed value."),
     ("a class label 0 or 1", False, "Only after you threshold it."),
     ("values that sum to 1", False, "That's softmax over a vector."),
     ("a gradient", False, "It's an activation, not a derivative.")]),
 MC("Softmax returns…",
    [("values ≥ 0 that sum to 1", True, "A probability distribution."),
     ("a single value in (0,1)", False, "That's the sigmoid."),
     ("the largest input only", False, "That's argmax, not softmax."),
     ("the model's weights", False, "It transforms scores, not parameters.")]),
 MC("Logistic regression is a line…",
    [("passed through a sigmoid", True, "w·x+b, then squashed to a probability."),
     ("passed through a softmax", False, "Softmax is for several classes at once."),
     ("fitted by k-means", False, "k-means is unsupervised clustering."),
     ("scored by MSE", False, "Classification uses a probability loss, not MSE.")]),
 MC("Train error falls, test error rises. This is…",
    [("overfitting", True, "Memorising noise; keep a test set."),
     ("underfitting", False, "That keeps both errors high."),
     ("class imbalance", False, "A metric issue, not this curve."),
     ("a rate too small", False, "Complexity, not step size, drives this.")]),
 MC("Attention weights are the…",
    [("softmax of query·key scores", True, "They sum to 1 across tokens."),
     ("cosine of the embeddings", False, "Close idea (a dot product), but not the definition."),
     ("sigmoid of the values", False, "Values are mixed after, not squashed."),
     ("gradient of the loss", False, "No loss is computed here.")]),
 MC("GD, logistic regression and LLM training all…",
    [("lower a loss via gradients", True, "The same engine at every scale."),
     ("end in a softmax layer", False, "Often true, but not the shared core."),
     ("need labelled images", False, "None needs images specifically."),
     ("start with k-means", False, "Clustering isn't part of them.")]),
 MC("Embedding closeness is measured by…",
    [("cosine similarity", True, "Angle between the vectors."),
     ("mean squared error", False, "A regression loss, not a similarity."),
     ("softmax probability", False, "That normalises scores, not distance."),
     ("the learning rate", False, "A training knob, not a measure.")]),
 MC("More capacity raised test error. Best fix?",
    [("reduce capacity or add data", True, "Attack the overfitting directly."),
     ("train for more epochs", False, "Real knob, but it worsens overfitting."),
     ("raise the learning rate", False, "Real knob, but unrelated to this."),
     ("lower the temperature", False, "Temperature is for generation, not this.")]),
 MC("With 95% accuracy on data that is 95% one class, what do you check…",
    [("precision and recall", True, "Accuracy hides an 'always-majority' model."),
     ("the R² score", False, "R² is for regression, not this."),
     ("the training loss", False, "Useful, but it won't reveal the imbalance."),
     ("the learning rate", False, "Irrelevant to the metric problem.")]),
 MC("Lowering temperature toward 0 makes output…",
    [("more deterministic", True, "Safer but less creative."),
     ("more diverse", False, "That's higher temperature."),
     ("more factually correct", False, "It doesn't fix wrong facts."),
     ("shorter", False, "Length isn't set by temperature.")]),
 MC("An LLM invents a citation because it…",
    [("optimises plausibility, not truth", True, "Verify every fact against sources."),
     ("overfit its training data", False, "Real concept, but not the cause here."),
     ("used too low a temperature", False, "Low T doesn't cause hallucination."),
     ("had a non-normalised softmax", False, "Technical-sounding, but not the reason.")]),
]

def show_quiz():
    """Render the quiz (defined above in setup). Falls back to plain text."""
    try:
        from jupyterquiz import display_quiz
        display_quiz(questions)
    except Exception as e:
        print("jupyterquiz not available (%s). Questions as text:" % e)
        for i, q in enumerate(questions, 1):
            print("\n%d. %s" % (i, q["question"]))
            for a in q["answers"]:
                print("   [%s] %s" % ("x" if a["correct"] else " ", a["answer"]))

use_profile("bioinformatics")
set_notebook("ml-llm-ai", "Machine Learning, LLMs & AI")
set_metadata(
    thema="ml.ml-llm-ai", kurse=[],   # E39a: Katalog-Schlüssel (vorläufig, Nutzer entscheidet)
    title="Machine Learning, LLMs & AI",
    subtitle="Explained step by step",
    authors=["Samuel Wiese"],
    institution="Fakultät für Chemie und Pharmazie, Albert-Ludwigs-Universität Freiburg",
    licence="CC BY-SA 4.0",
    licence_url="https://creativecommons.org/licenses/by-sa/4.0/",
    version=NB_VERSION,
    date="2026-12",
    doi="", repo="https://github.com/justSase/digichemjn",
    audience="Pharmacy (state examination) and Master Chemistry",
    prerequisites="School mathematics; reading simple Python helps but is not required",
    prerequisites_de="Schulmathematik; einfaches Python lesen zu können hilft, ist aber nicht nötig",   # R9: Vorwissen auf Deutsch (Startseite der App)
    keywords=["machine learning", "neural networks", _nbL("embeddings", "Embeddings"), _nbL("attention", "Attention"), "language models",
              "OER", "Jupyter", "DigiChemJN"],
    source="Own text; sources in the references",
)
ML_MODE = notebook_mode()           # R3 · 18: read once, before the first chapter

# --- learning goals (R5: were a list inside teaches.py; one source now for the table, the cover and the OER record)
register_goals([
 ("K3", "basic", "explain the ML workflow, tell supervised from unsupervised learning and say where LLMs fit"),
 ("K3", "basic", "interpret how weight, bias, learning rate and temperature shape a prediction by changing one at a time"),
 ("K2", "intermediate", "implement the loss, the sigmoid, softmax, a gradient step and a sampler in a few lines of Python"),
 ("K3", "intermediate", "describe neural networks, embeddings and attention, the core of modern language models"),
 ("K5", "advanced", "judge a model critically (over- and underfitting, metrics) and state the limits of AI and LLMs"),
 ("K4", "advanced", "apply the ideas to a chemistry example and document it reproducibly"),
])
# --- tasks (R5, 23.11.2026): the six coding exercises are tasks of their own — coding only, no written part, they lock
# no chapter (build_chapter: coding-only chapter); in mode "calc" nothing is built, so nothing is registered
register_tasks(([
    ("t1", "1 · coding", "ch3",  "The loss in code: my_mse()"),
    ("t2", "2 · coding", "ch4",  "One step downhill: gd_step()"),
    ("t3", "3 · coding", "ch5",  "The sigmoid: my_sigmoid()"),
    ("t4", "4 · coding", "ch9",  "Similarity: cosine()"),
    ("t5", "5 · coding", "ch10", "Scores to probabilities: my_softmax()"),
    ("t6", "6 · coding", "ch11", "Temperature: apply_temperature()"),
] if builds_code() else []) + [("t7", "7 · choice", "ch12", "Check a source")])
set_time_rule(chapter=3, task=5, figure=2, coding=10)

# --- sources (R5: moved here from ch17.py; refs.py of the Vorlage writes the list in first-citation order)
BIB = {
  1: ("D. E. Rumelhart, G. E. Hinton, R. J. Williams, &ldquo;Learning representations by "
      "back-propagating errors&rdquo;, <i>Nature</i> <b>1986</b>, <i>323</i>, 533&ndash;536. "
      "DOI: <a href='https://doi.org/10.1038/323533a0'>10.1038/323533a0</a>."),
  2: ("Y. LeCun, Y. Bengio, G. Hinton, &ldquo;Deep learning&rdquo;, <i>Nature</i> <b>2015</b>, "
      "<i>521</i>, 436&ndash;444. DOI: <a href='https://doi.org/10.1038/nature14539'>10.1038/nature14539</a>."),
  3: ("A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, L. Kaiser, "
      "I. Polosukhin, &ldquo;Attention Is All You Need&rdquo;, <i>Advances in Neural Information "
      "Processing Systems (NeurIPS)</i> <b>2017</b>. arXiv: "
      "<a href='https://arxiv.org/abs/1706.03762'>1706.03762</a>."),
  4: ("I. Goodfellow, Y. Bengio, A. Courville, <i>Deep Learning</i>, MIT Press, <b>2016</b>. "
      "Freely available at <a href='https://www.deeplearningbook.org'>deeplearningbook.org</a>."),
  5: ("C. M. Bishop, <i>Pattern Recognition and Machine Learning</i>, Springer, <b>2006</b>. "
      "Freely available at "
      "<a href='https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/'>"
      "microsoft.com/research</a>."),
  6: ("T. Hastie, R. Tibshirani, J. Friedman, <i>The Elements of Statistical Learning</i>, "
      "2nd ed., Springer, <b>2009</b>. Freely available at "
      "<a href='https://hastie.su.domains/ElemStatLearn/'>hastie.su.domains/ElemStatLearn</a>."),
  7: ("T. Mikolov, K. Chen, G. Corrado, J. Dean, &ldquo;Efficient Estimation of Word "
      "Representations in Vector Space&rdquo;, <b>2013</b>. arXiv: "
      "<a href='https://arxiv.org/abs/1301.3781'>1301.3781</a>."),
  8: ("J. S. Delaney, &ldquo;ESOL: Estimating Aqueous Solubility Directly from Molecular "
      "Structure&rdquo;, <i>J. Chem. Inf. Comput. Sci.</i> <b>2004</b>, <i>44</i>, 1000&ndash;1005. "
      "DOI: <a href='https://doi.org/10.1021/ci034243x'>10.1021/ci034243x</a>."),
  9: ("T. B. Brown, B. Mann, N. Ryder, et al., &ldquo;Language Models are Few-Shot "
      "Learners&rdquo; (GPT-3), <i>NeurIPS</i> <b>2020</b>. arXiv: "
      "<a href='https://arxiv.org/abs/2005.14165'>2005.14165</a>."),
  10: ("A. Holtzman, J. Buys, L. Du, M. Forbes, Y. Choi, &ldquo;The Curious Case of Neural "
       "Text Degeneration&rdquo;, <i>ICLR</i> <b>2020</b>. arXiv: "
       "<a href='https://arxiv.org/abs/1904.09751'>1904.09751</a>."),
  11: ("Z. Ji, N. Lee, R. Frieske, et al., &ldquo;Survey of Hallucination in Natural Language "
       "Generation&rdquo;, <i>ACM Computing Surveys</i> <b>2023</b>, <i>55</i>(12), Article 248. "
       "DOI: <a href='https://doi.org/10.1145/3571730'>10.1145/3571730</a>."),
  12: ("E. M. Bender, T. Gebru, A. McMillan-Major, S. Shmitchell, &ldquo;On the Dangers of "
       "Stochastic Parrots: Can Language Models Be Too Big?&rdquo;, <i>ACM FAccT</i> <b>2021</b>. "
       "DOI: <a href='https://doi.org/10.1145/3442188.3445922'>10.1145/3442188.3445922</a>."),
  13: ("M. D. Wilkinson, M. Dumontier, IJ. J. Aalbersberg, et al., &ldquo;The FAIR Guiding "
       "Principles for scientific data management and stewardship&rdquo;, <i>Scientific Data</i> "
       "<b>2016</b>, <i>3</i>, 160018. DOI: "
       "<a href='https://doi.org/10.1038/sdata.2016.18'>10.1038/sdata.2016.18</a>."),
  14: ("F. Pedregosa, G. Varoquaux, A. Gramfort, et al., &ldquo;Scikit-learn: Machine Learning "
       "in Python&rdquo;, <i>Journal of Machine Learning Research</i> <b>2011</b>, <i>12</i>, "
       "2825&ndash;2830. <a href='https://www.jmlr.org/papers/v12/pedregosa11a.html'>jmlr.org</a>."),
  15: ("N. J. A. Sloane (ed.), &ldquo;Decimal expansion of <i>e</i>&rdquo;, Sequence A001113 in the "
       "<i>On-Line Encyclopedia of Integer Sequences</i> (OEIS). "
       "<a href='https://oeis.org/A001113'>oeis.org/A001113</a>."),
  16: ("W. H. Walters, E. I. Wilder, &ldquo;Fabrication and errors in the bibliographic citations generated by "
       "ChatGPT&rdquo;, <i>Scientific Reports</i> <b>2023</b>, <i>13</i>, 14045. DOI: "
       "<a href='https://doi.org/10.1038/s41598-023-41032-5'>10.1038/s41598-023-41032-5</a>."),
}

# n2 (27.12.2026, Sase): "Das Wichtigste" at the end of each chapter, English and German side by side
register_keypoints({
 1: [_nbL("In machine learning the computer finds the rule from examples.",
          "Beim maschinellen Lernen findet der Computer die Regel aus Beispielen."),
     _nbL("Learning means making a loss smaller.",
          "Lernen heißt, einen Verlust kleiner zu machen.")],
 2: [_nbL("A line has two parameters: the weight w and the bias b.",
          "Eine Gerade hat zwei Parameter: das Gewicht w und den Bias b."),
     _nbL("w sets the slope, b shifts the line up or down.",
          "w legt die Steigung fest, b verschiebt die Gerade nach oben oder unten.")],
 3: [_nbL("The loss says in one number how wrong the model is.",
          "Der Verlust sagt mit einer Zahl, wie falsch das Modell liegt."),
     _nbL("The mean squared error punishes large errors most.",
          "Der mittlere quadratische Fehler bestraft große Fehler am stärksten.")],
 4: [_nbL("Gradient descent goes downhill on the loss, step by step.",
          "Der Gradientenabstieg geht auf dem Verlust Schritt für Schritt bergab."),
     _nbL("Too small a learning rate is slow; with too large a one the loss runs away.",
          "Eine zu kleine Lernrate ist langsam, bei einer zu großen läuft der Verlust davon.")],
 5: [_nbL("The sigmoid turns any number into a probability between 0 and 1.",
          "Die Sigmoidfunktion macht aus jeder Zahl eine Wahrscheinlichkeit zwischen 0 und 1."),
     _nbL("The model decides at 0.5; there lies the boundary between the classes.",
          "Bei 0,5 entscheidet das Modell; dort liegt die Grenze zwischen den Klassen.")],
 6: [_nbL("Too simple: both errors are high. Too flexible: the test error rises.",
          "Zu einfach: beide Fehler sind hoch. Zu biegsam: Der Testfehler steigt."),
     _nbL("Always keep test data back.",
          "Halte immer Testdaten zurück.")],
 7: [_nbL("A neuron forms a weighted sum and passes it through an activation function.",
          "Ein Neuron bildet eine gewichtete Summe und schickt sie durch eine Aktivierungsfunktion."),
     _nbL("Without this non-linearity, many layers would be no more than one line.",
          "Ohne diese Nichtlinearität wären viele Schichten nicht mehr als eine Gerade.")],
 8: [_nbL("k-means finds groups in data without labels.",
          "k-Means findet Gruppen in Daten ohne Beschriftung."),
     _nbL("You choose the number of groups k yourself.",
          "Die Zahl der Gruppen k wählst du selbst.")],
 9: [_nbL("Text becomes tokens, and tokens become vectors.",
          "Aus Text werden Tokens, aus Tokens werden Vektoren."),
     _nbL("Similar meanings lie close together; cosine similarity measures this.",
          "Ähnliche Bedeutungen liegen nahe beieinander, das misst die Kosinus-Ähnlichkeit.")],
 10: [_nbL("Attention says how strongly a token looks at the others.",
          "Attention sagt, wie stark ein Token auf die anderen schaut."),
     _nbL("The weights come from a softmax and always add up to 1.",
          "Die Gewichte kommen aus einer Softmax und ergeben zusammen immer 1.")],
 11: [_nbL("A language model gives a probability for every possible next token.",
          "Ein Sprachmodell gibt jedem möglichen nächsten Token eine Wahrscheinlichkeit."),
     _nbL("Low temperature makes the text predictable, high temperature makes it varied and error-prone.",
          "Eine niedrige Temperatur macht den Text vorhersagbar, eine hohe abwechslungsreich und fehleranfällig.")],
  12: [_nbL("A language model has learned which words are likely, not which statements are true.",
          "Ein Sprachmodell hat gelernt, welche Wörter wahrscheinlich sind, nicht welche Aussagen stimmen."),
     _nbL("Check facts, numbers and sources where they come from, and run code before you trust it.",
          "Prüf Fakten, Zahlen und Quellen dort, wo sie herkommen, und führ Code aus, bevor du ihm traust.")],
 13: [_nbL("Evaluate on data that was held back.",
          "Bewerte auf zurückgehaltenen Daten."),
     _nbL("With unbalanced classes accuracy is misleading; then report precision and recall.",
          "Bei ungleich großen Klassen täuscht die Treffsicherheit; nenne dann Präzision und Recall.")],
})

notebook_start()
# (no "Ready." print — the input bar is hidden, so any stray output would show)
