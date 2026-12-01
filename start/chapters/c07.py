_intro = note_box(
  "The last thing the format does is get out of the way. This chapter is about the parts of the "
  "notebook that are addressed to you as an author rather than as a reader.")

# R5 (22.11.2026, Werkstatt R5-Notebooks) — rewritten where it described the Lab (a bar on the timeline, a circle on
# the rail, "Bring your own data" as the last section — that section is not built for now, E25.l).
info = note_box(
  "<b>The licence.</b> Every notebook in this catalogue is <b>CC BY-SA 4.0</b>" + cite(8) + ": you may copy "
  "it, change it, translate it, cut it up and teach from the pieces, commercially or not, on two conditions "
  "— credit the source, and pass the result on under the same licence. The second condition keeps a "
  "teaching catalogue from being quietly closed, and it is why every notebook ends with its full record, "
  "ready to be cited" + cite(7) + ".<br><br>"
  "<b>Your own cells.</b> In Jupyter you can add cells under the reading window at any time. That is where "
  "the guided part stops and yours begins: plot something the author did not think of, or check a claim "
  "from the text with your own numbers.<br><br>"
  "<b>Writing a chapter.</b> Authoring is one function call. <code>build_chapter(n, title, intro=…, "
  "info=…, viz=…, practice=…, interp=…)</code> takes the five parts of chapter 2 and makes a chapter that "
  "looks exactly like the ones here: the same boxes, an entry in Contents, its exercise and its place in "
  "the chain of locks. You supply the subject and the hints; the toolkit supplies everything else. The "
  "<b>Vorlage</b> notebook in the catalogue is the template to start from.<br><br>"
  "<b>Try it below.</b> The block under this text is real Python. Change one of the three values and run "
  "it. It needs Python with numpy and matplotlib: in Jupyter it runs in the kernel, in the reading window "
  "it runs in the browser where the site provides them.")

_code = '''# Your own code. Change the three values and run it.
# (Plain numpy and matplotlib, so it also runs in a new cell of your own.)
import numpy as np
import matplotlib.pyplot as plt

# --- change these three lines ------------------------------------------
label   = "my first plot"
n       = 200
noise   = 0.25
# -----------------------------------------------------------------------

x = np.linspace(0, 4*np.pi, n)
y = np.sin(x) + noise*np.random.default_rng(7).normal(size=n)

fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.plot(x, y, lw=1.6, label=label)
ax.plot(x, np.sin(x), lw=2.2, label="without the noise")
ax.set_xlabel("x"); ax.set_ylabel("y")
ax.legend(loc="upper right")
plt.show()

print("drew %d points with noise %.2f" % (n, noise))
'''

def _ans_c07(idx, label):
    if idx == 1:
        return True, ("Correct. BY is the attribution, SA is the obligation to pass your version "
                      "on under the same terms — that is what keeps the catalogue open.")
    if idx == 0:
        return False, ("Commercial use is explicitly allowed by CC BY-SA. The restriction you "
                       "are thinking of is the NC clause, which this licence does not have.")
    if idx == 2:
        return False, ("You may change it freely — that is the whole point of the empty cell and "
                       "of the build script being part of the material.")
    return False, ("Attribution is required, but it is not the only condition. Look at what the "
                   "second half of the licence name asks for.")

practice = [
  exercise_box("", taskline(
    "<b>Run the block above at least once, with one of the three values changed.</b> Then answer "
    "the question about the licence that lets you do this — and about what it asks in return.")),
  choice_answer("Under CC BY-SA 4.0 I may reuse this notebook provided that …",
    ["… I do not use it commercially.",
     "… I credit the source and license my version under the same terms.",
     "… I do not change it.",
     "… I credit the source; there is no other condition."],
    _ans_c07, task="t7", answer=lambda: 1),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t7", [
    "CC BY-SA has two parts after CC: BY and SA. Each stands for one condition.",
    "BY means attribution: name the source. SA means share alike: what you make from it carries the same licence. Which answer names both, and nothing more?",
  ], forbid=("… I credit the source and license my version under the same terms.",)),
]

interp = interpretation_box(
  "A teaching notebook that cannot be taken apart is a video with extra steps. The two cells, "
  "the build script, the licence and the empty cell at the bottom all point the same way: this "
  "is <b>material</b>, not a product. The most useful thing you can do after finishing a "
  "notebook is to change one chapter of it and hand it to somebody else.")

build_chapter(7, "Making it yours", info=info, intro=_intro,
              body=[editable_runner(_code, run_label="Run ▶", height="430px")],
              practice=practice, interp=interp, task="t7", locked_by="t6")
