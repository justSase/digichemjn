# R5 (22.11.2026, Werkstatt R5-Notebooks) — rewritten for the reading window: a chapter is a page of its own with
# sections (Contents lists them: text, figure, exercise, coding exercise, end of chapter); no folds any more.
_intro = note_box(
  "Every chapter in every notebook of this catalogue has the same parts in the same order. Once you have "
  "seen them here, you know where everything is in any other notebook.")

info = note_box(
  "<b>1 · The key message</b> — a short note at the top: what this chapter is about and how it follows "
  "from the one before. It is the part to reread the night before an exam.<br><br>"
  "<b>2 · The idea</b> — the text with its formula and a list of every symbol in it. Symbols are listed "
  "even when they look obvious, so you never have to guess whether <i>b</i> still means what it meant "
  "two chapters ago.<br><br>"
  "<b>3 · The figure</b> — a picture with sliders. The axes stay fixed while you drag: if the frame "
  "moved with the data, you could not tell a change in the curve from a change in the view.<br><br>"
  "<b>4 · The exercise</b> — exactly one, with your own numbers. Under it there is often an optional "
  "coding exercise that asks the same thing in Python.<br><br>"
  "<b>5 · The takeaway</b> — one paragraph at the end of the chapter that says what it was for. If you "
  "read nothing else, read the key message at the top and the takeaway at the end.<br><br>"
  "In the reading window each chapter is a page of its own. <b>Contents</b> lists the parts of every "
  "chapter, so you can jump straight to the figure or the exercise.")

_PARTS = ["key message", "idea", "figure", "exercise", "takeaway"]

def _render_c02(part=1):
    heights = [1.0, 2.4, 2.0, 2.0, 1.2]
    labels = ["1  key message", "2  idea: text, formula, symbols",
              "3  figure with sliders", "4  exercise (+ optional code)", "5  takeaway"]
    colours = [PAL["ghost"], PAL["z2"], PAL["aux"], PAL["warn"], PAL["sum"]]
    fig, ax = fixed_canvas(figsize=(7.2, 4.6), left=.02, right=.98, top=.97, bottom=.03)
    ax.set_xlim(0, 10); ax.set_ylim(0, 9.4); ax.axis("off")
    y = 9.2
    for i, h in enumerate(heights):
        on = (i == part)
        ax.add_patch(plt.Rectangle((1.0, y - h + .08), 8.0, h - .16, facecolor=colours[i],
                                   alpha=.30 if on else .08, edgecolor="none", zorder=1))
        ax.add_patch(plt.Rectangle((1.0, y - h + .08), 8.0, h - .16, fill=False, edgecolor=colours[i],
                                   lw=2.4 if on else 1.0, zorder=2))
        ax.text(1.35, y - h / 2, labels[i], fontsize=13, fontweight="bold" if on else "normal",
                color=PLOT_INK, va="center", zorder=3)
        y -= h
    return fig

def _read_c02(part=1):
    what = ["read it first", "the reference part", "drag the sliders",
            "one exercise, your numbers", "read it last"]
    return readout([(_nbL("marked", "markiert"), [_nbL("key message", "Kernaussage"), _nbL("idea", "Idee"), _nbL("figure", "Abbildung"), _nbL("exercise", "Übung"), _nbL("takeaway", "Merksatz")][part]), ("what to do", what[part]), ("parts in total", "5")])

viz = [viz_intro_box("",
    "The parts of one chapter, from top to bottom. Move <b>part</b> to mark each in turn — the chapter you "
    "are reading right now is built from exactly these five.")]
viz += slider_plot(_render_c02, {"part": IntSlider(value=1, min=0, max=4, step=1,
                                                   description=_nbL("part", "Teil"))},
                   readout_fn=_read_c02)

def _ans_c02(idx, label):
    if idx == 2:
        return True, ("Correct. An axis that rescales while you drag makes every change look the same.")
    if idx == 0:
        return False, ("The size of the file does not depend on the axes. Think about what you are trying "
                       "to see while you drag.")
    if idx == 1:
        return False, ("Nothing is hidden from you, and fixed axes hide nothing either.")
    return False, ("The pictures are drawn in advance, so speed is not the reason.")

practice = [
  exercise_box("", taskline(
    "<b>Drag the slider of the figure above, then answer:</b> why do the axes of a figure stay fixed "
    "while you drag?")),
  choice_answer("The axes stay fixed because …",
    ["… fixed axes make the file smaller.",
     "… the content is hidden until you have read the chapter.",
     "… only then can you tell a change in the curve from a change in the view.",
     "… the figure would otherwise load too slowly."],
    _ans_c02, task="t2", answer=lambda: 2),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t2", [
    "Drag the slider slowly and watch two things at once: the curve and the numbers on the axes.",
    "If the axes moved with every step, could you still say whether the curve got steeper, or only the scale changed?",
  ], forbid=("… only then can you tell a change in the curve from a change in the view.",)),
]

interp = interpretation_box(
  "The repetition is the feature. The same parts in the same order cost you nothing to learn twice, and "
  "a reader who opens a notebook in the middle still knows what they are looking at. When you write your "
  "own chapter (chapter 7), keep the order even if you leave parts out.")

build_chapter(2, "The anatomy of a chapter", figure="The five parts of a chapter", info=info, intro=_intro,
              viz=viz, practice=practice, interp=interp, task="t2", locked_by="t1")
