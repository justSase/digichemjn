# n2 (27.12.2026, Sase): what language models can do and what not, one real count and one choice (before: a single paragraph)
info = note_box(
  "A modern LLM is nothing exotic. It scales up exactly the pieces you have just seen: <b>tokens "
  "&rarr; embeddings &rarr; many attention layers &rarr; softmax over the vocabulary</b>. It is trained by "
  "next-token prediction (<b>pre-training</b>), then adapted (<b>fine-tuning</b>, instruction-tuning, "
  "RLHF) and steered by <b>prompting</b>" + cite(2, 9) + ".<br><br>"
  "<b>Try it yourself.</b> Each of these can be checked in a few minutes."
  "<div style='margin:14px 0'>" + make_table(
      [_nbL("about", "Thema"), _nbL("ask the model for", "frag das Modell"), _nbL("check it like this", "so prüfst du es")],
      [[_nbL("sources", "Quellen"), _nbL("three papers on cefazolin with DOI", "drei Arbeiten zu Cefazolin mit DOI"), _nbL("open every DOI: do title and authors match?", "jede DOI öffnen: Passen Titel und Autoren?")],
       [_nbL("arithmetic", "Rechnen"), _nbL("4837 · 2916", "4837 · 2916"), _nbL("calculator: 14 104 692", "Taschenrechner: 14 104 692")],
       [_nbL("code", "Code"), _nbL("a function that turns k into a half-life", "eine Funktion, die aus k die Halbwertszeit rechnet"), _nbL("run it: k = 0.25 per hour gives 2.77 h", "ausführen: k = 0,25 pro Stunde ergibt 2,77 h")],
       [_nbL("summary", "Texte"), _nbL("a summary of a page of your script", "fasse eine Seite deines Skripts zusammen"), _nbL("find every sentence on the page", "jeden Satz auf der Seite wiederfinden")],
       [_nbL("reliability", "Verlässlichkeit"), _nbL("the same question twice", "zweimal dieselbe Frage"), _nbL("compare the two answers", "die beiden Antworten vergleichen")]], scheme="info") + "</div>"
  "The reason lies in the training. The model has learned which words are likely to follow, not whether a statement is "
  "true. If a fact is missing, it still writes a sentence that sounds right. This is called a <b>hallucination</b>" + cite(11) + "."
  "<br><br><b>An example.</b> In 2023 two researchers had ChatGPT write 84 short papers and checked all 636 references. "
  "With GPT-3.5, 55 percent of the cited works did not exist, with GPT-4 it was 18 percent" + cite(16) + ". An invented "
  "reference looks exactly like a real one.")

_OPTS_t7 = ["Open every DOI and check whether title and authors match.",
            "Ask the model whether the sources are real.",
            "Use them, because a DOI is always unique.",
            "Lower the temperature and take the new answer."]

def _ans_t7(i, label):
    if i == 0:
        return True, "Right. Only the publisher's page or a database shows whether the paper exists and says what you need."
    if i == 1:
        return False, "The model answers this question the same way: with likely words. It cannot look anything up by itself."
    if i == 2:
        return False, "A DOI is unique, but a model can invent one or attach a real one to the wrong title."
    return False, "A low temperature only makes the most likely words more frequent. Likely does not mean true."

practice = [
  exercise_box("", taskline("<b>A language model names three papers with title, authors and DOI. What do you do first?</b>")
      + "<div>You want to cite them in a lab report.</div>"),
  choice_answer("Your first step:", _OPTS_t7, _ans_t7, task="t7", answer=lambda: 0),
  hint_steps("t7", ["What was the model trained for: for true statements or for likely words?",
                    "Look for the step that does not rely on the model at all."], forbid=(_OPTS_t7[0],)),
]

interp = interpretation_box(
  "A language model writes <b>likely</b> text, not checked text. For facts, numbers, sources and code <b>you</b> are "
  "responsible: check them before you use them.")

build_chapter(12, "What LLMs are and are not", info=info, practice=practice, interp=interp, task="t7")
