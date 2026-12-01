# R5 (22.11.2026, Werkstatt R5-Notebooks) — ONE CHAPTER "CONCLUSION", as in the Vorlage (E30 A1) and Complex
# (E21.13): the summary of ch16.py as the text of a paper's conclusion, the glossary of glossary.py as the table
# the reading window takes its glossary from, and the remarks of ch_limits.py as their own box.
_terms = [
  ("Parameter (weight or bias)", "A number the model learns."),
  ("Loss", "How wrong the model is; training minimises it."),
  ("Gradient descent", "Repeatedly stepping downhill on the loss."),
  ("Learning rate", "The step size of gradient descent."),
  ("Activation", "The non-linearity inside a neuron, such as ReLU, sigmoid or tanh."),
  ("Sigmoid and softmax", "Functions that turn scores into a probability or a probability distribution."),
  ("Overfitting and underfitting", "Fitting the training noise versus being too simple to capture the pattern."),
  ("Embedding", "A vector that represents a token, where nearby vectors mean similar meaning."),
  ("Attention", "Weighting other tokens by their relevance; it is the core of transformers."),
  ("Temperature", "A sampling knob where low values stay safe and repetitive while high values become creative and erratic."),
  ("Supervised and unsupervised", "Learning from labelled examples versus finding structure in unlabelled data."),
]

def _table(rows, pad):
    return ("<table style='border-collapse:collapse;margin:12px auto 0'>%s</table>" % "".join(
        "<tr><td style='padding:%s 16px %s 0;vertical-align:top;white-space:nowrap'><b>%s</b></td>"
        "<td style='padding:%s 0'>%s</td></tr>" % (pad, pad, a, pad, b) for a, b in rows))
_limits = (
  "Every model in this notebook can be wrong, so its output always has to be checked against measured data "
  "and domain knowledge. The habit of “verify the AI” applies to all of the methods below."
  "<div style='font-weight:700;color:#1a1a1a;margin:14px 0 4px'>Machine-learning models in general</div>"
  "<ul style='margin:4px 0 0;padding-left:20px'>"
  "<li><b>Overfitting:</b> A low training error does not guarantee good predictions on new data, so a model "
  "must always be judged on held-out data.</li>"
  "<li><b>Correlation is not causation:</b> A fitted trend describes an association in the data, not a "
  "mechanism, and a single feature can only ever explain part of the picture.</li>"
  "<li><b>Metrics can mislead:</b> On imbalanced data a high accuracy can hide a useless model, so the "
  "metric has to match the question (for example precision and recall).</li>"
  "<li><b>Data quality decides everything:</b> Small, biased, simulated or poorly documented data leads to "
  "unreliable models, so record the source, licence and a DOI and keep the work reproducible and FAIR"
  + cite(13) + ".</li>"
  "</ul>"
  "<div style='font-weight:700;color:#1a1a1a;margin:14px 0 4px'>Large language models in particular</div>"
  "<ul style='margin:4px 0 0;padding-left:20px'>"
  "<li><b>Hallucination:</b> A fluent answer can be confidently wrong, because the model optimises for "
  "plausibility rather than truth" + cite(11) + ".</li>"
  "<li><b>No built-in facts:</b> There is no database inside, so facts, numbers and citations must be "
  "checked against primary sources.</li>"
  "<li><b>Bias:</b> A model mirrors the biases present in its training data" + cite(12) + ".</li>"
  "<li><b>Non-determinism:</b> The prompt wording and the temperature both change the output.</li>"
  "<li><b>Stale knowledge:</b> A model only knows its training data up to its cut-off date.</li>"
  "</ul>"
  "<div style='margin-top:12px'>In science, treat any model as a fast but fallible assistant, and verify "
  "every claim, unit and reference against primary, measured sources.</div>")
build_chapter(None, "Conclusion", icon="📋", chapter_open=False, anchor="conclusion",
  info=conclusion([
    'This notebook built the ideas behind modern machine learning from a single line all the way up to large language models, and every step was something you could edit and run yourself. At its core, a <b>model</b> maps inputs to outputs through its <b>parameters</b>, and <b>learning</b> means adjusting those parameters to reduce a <b>loss</b>, a single number that measures how wrong the model currently is. <b>Gradient descent</b> carries out this adjustment by repeatedly stepping downhill on the loss, and the <b>learning rate</b> decides how large each step is. Placing a <b>sigmoid</b> on top of a straight line turns a regression into a classifier that outputs probabilities.',
    'A good model is the simplest one that still fits the data, because too much flexibility ends up memorising noise and then fails on new examples, which is exactly why a model is always judged on <b>held-out data</b> rather than on the data it was trained on. Stacking many simple non-linear units into a <b>neural network</b> lets it bend to capture complex patterns, while <b>unsupervised</b> methods such as k-means uncover structure in data that carries no labels at all.',
    'Turning words into vectors, called <b>embeddings</b>, places similar meanings close together, and <b>attention</b> lets every token weigh how much the others matter to it. A language model combines these pieces to <b>predict the next token</b>, and its <b>temperature</b> trades safety for creativity while sampling. A large language model is precisely this machinery, scaled up and trained on very large amounts of text.'],
    context='Throughout, the same warning applies: these models are powerful but <b>fallible</b>. They can overfit, mislead through a poorly chosen metric, hallucinate, or mirror the bias in their training data. You should therefore evaluate on held-out data, choose metrics that fit the question, <i>verify the AI</i> against primary sources, and document your data and code so that the whole analysis stays reproducible and <b>FAIR</b>.'),
  body=[note_box("<b>Glossary</b>" + _table(_terms, "4px")),
        note_box("<b>Remarks and limits</b><div style='margin-top:8px'>" + _limits + "</div>", grey=True)])
