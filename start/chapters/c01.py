# R5 (22.11.2026, Werkstatt R5-Notebooks) — REWRITTEN FOR THE READING WINDOW (R4 reader, toolkit 2026-11-22b).
# The old text described the Lab document: Pyodide building every widget on Run All, the panel appearing last,
# "Loading widget…" after a reload. The download cell now carries the package — the document, built in advance —
# and the reading window opens it. Same two cells, same idea, true again.
_intro = note_box(
  "Open this notebook's file in a text editor and you find <b>two cells</b>. The first is one line that "
  "says what to run. The second is a single code cell. Everything you read here comes out of that one cell.")

info = note_box(
  ("A classical teaching notebook is a long ladder of small cells, and you are expected to run them "
   "in order. It goes wrong in three ordinary ways. Somebody runs cell 12 before cell 7 and gets an "
   "error that has nothing to do with the subject. Somebody changes a cell by accident and cannot "
   "get it back. Somebody closes the tab and comes back to a document whose state is spread over "
   "forty cells.<br><br><b>Two cells remove all three problems.</b> There is no order to get wrong, "
   "because there is one cell. There is nothing to change by accident, because the cell is folded "
   "away and locked. And <i>run the cell</i> is a complete repair instruction from any "
   "state.<br><br><b>What the cell does.</b> It carries this notebook as a finished package: the "
   "text, the figures, the exercises and the checks, all built in advance. Running it unpacks the "
   "package and opens the <b>reading window</b> you are looking at. Nothing is downloaded and "
   "nothing is installed, so it takes a second, not a minute.<br><br><b>Your progress is not in the "
   "cell.</b> In Jupyter it lives in the storage of your browser. On the digiChemJN website it is "
   "kept with your account; without an account it lasts until you reload the page (chapter 6). That "
   "is why running the cell again never loses anything."))

def _render_c01(step=4):
    stages = [
      ("the .ipynb file", "two cells on disk:\na start line and one code cell"),
      ("run the cell", "or Run ▸ Run All Cells;\nthe same thing here"),
      ("the package unpacks", "text, figures and exercises,\nbuilt before you got the file"),
      ("the window opens", "at the place where\nyou stopped last time"),
      ("your progress appears", "read from this browser,\nnot from the file"),
    ]
    fig, ax = fixed_canvas(figsize=(7.2, 4.6), left=.02, right=.98, top=.97, bottom=.03)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    y = 9.7
    for i, (head, body) in enumerate(stages):
        on = i <= step
        ax.add_patch(plt.Rectangle((0.4, y - 1.5), 9.2, 1.62, facecolor=PAL["z2"],
                                   alpha=.22 if on else .06, edgecolor="none", zorder=1))
        ax.add_patch(plt.Rectangle((0.4, y - 1.5), 9.2, 1.62, fill=False,
                                   edgecolor=PAL["z2"] if on else PAL["ghost"], lw=2.0 if i == step else 1.0, zorder=2))
        ax.text(0.7, y - .69, "%d  %s" % (i + 1, head), color=PLOT_INK, fontsize=13,
                fontweight="bold" if on else "normal", va="center", zorder=3)
        ax.text(5.25, y - .69, body, color=PLOT_INK, fontsize=12.5, va="center", zorder=3,
                linespacing=1.3, alpha=1.0 if on else .55)
        y -= 1.92
    return fig

def _read_c01(step=4):
    return readout([(_nbL("step", "Schritt"), "%d of 5" % (step + 1)),
                    ("still to come", "%d" % (4 - step)),
                    ("cells involved", "1"),
                    ("file changed", _nbL("no", "nein"))])

viz = [viz_intro_box("",
    "Move <b>step</b> through what happens when you run the cell. Note that the file never changes: the "
    "document is unpacked anew each time from the same two cells. That is why the repair instruction is "
    "so short — there is no stored state to fix.")]
viz += slider_plot(_render_c01, {"step": IntSlider(value=4, min=0, max=4, step=1,
                                                   description=_nbL("step", "Schritt"))},
                   readout_fn=_read_c01)

def _ans_c01(idx, label):
    if idx == 0:
        return True, ("Correct. The window is unpacked anew from the cell; your answers were never in the "
                      "cell, they are in the browser's storage.")
    if idx == 1:
        return False, ("The saved output of the file is only a still preview, without buttons. The window "
                       "comes back only when the cell runs.")
    if idx == 2:
        return False, ("Nothing is lost: the file is unchanged, and your answers are kept by the browser, "
                       "not by the cell.")
    return False, ("Your numbers come from the same seed every time. Look at what the question asks: what "
                   "happens to your answers?")

practice = [
  exercise_box("", taskline(
    ("<b>You opened the downloaded file in Jupyter and answered two exercises. What happens to your "
     "answers when you reload the page and run the cell again?</b>"))
    + "<div>Think about where each part lives: the window comes out of the cell, your answers are kept "
      "by the browser.</div>"),
  choice_answer("After a reload and running the cell again:",
    ["My answers are still there; only the window had to start again.",
     "Everything came back from the saved output; nothing had to run.",
     "My answers were lost together with the window.",
     "Only the numbers of the exercises were lost."],
    _ans_c01, task="t1", answer=lambda: 0),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t1", [
    "Think about where your answers are kept: in the window, or somewhere that outlives the window?",
    ("This chapter says it: in Jupyter the browser keeps your progress under the notebook's name, and "
     "the cell only builds the window anew. What is lost on a reload, and what is not?"),
  ], forbid=("My answers are still there; only the window had to start again.",)),
  code_fold(
    "# How many cells does the file of this notebook have?\n"
    "\n"
    "def cell_count():\n"
    "    return ...\n",
    lambda g: _check_c01(g), task="t1",
    task_text="Write <code>cell_count()</code> that returns the number of cells in the file of this "
              "notebook (not the number of chapters).",
    solution="def cell_count():\n"
             "    return 2      # the start line and the one code cell\n"),
]

def _check_c01(g):
    f = g.get("cell_count")
    if not callable(f):
        return False, "Define a function called cell_count() that takes no arguments."
    try:
        v = f()
    except Exception as e:
        return False, "cell_count() raised %r." % (e,)
    if v == 2:
        return True, "Two: the start line and the one code cell."
    if isinstance(v, int) and v > 2:
        return False, ("You are counting the chapters, not the cells. Everything you read comes out of a "
                       "single cell.")
    return False, "Not quite — count what is in the .ipynb file, not what is on the screen."

interp = interpretation_box(
  "The document you are reading is <b>unpacked, not stored as you left it</b>. That one decision makes "
  "<i>run the cell</i> a complete repair instruction, and it makes the notebook safe to hand to someone "
  "who has never seen Jupyter.")

build_chapter(1, "Two cells, and why", figure="What running the cell does", info=info, intro=_intro, viz=viz,
              practice=practice, interp=interp, task="t1")
