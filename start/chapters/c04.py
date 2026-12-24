# R5 (22.11.2026, Werkstatt R5-Notebooks) — rewritten for the reading window: a locked chapter is a page with its
# reason and two ways on (to the exercise, or skip and read on) plus a preview; Contents marks it "still locked".
# The old text named a button "Open anyway" and the rail of the Lab.
_intro = note_box(
  "Chapters open one after another. This is the feature most often mistaken for grading, and the "
  "difference matters, because what you believe a lock is changes how you behave in front of it.")

info = note_box(
  ("<b>What a lock does.</b> A chapter whose exercise you have not answered yet shows a short page "
   "instead: one sentence saying what opens it, and <b>two ways on</b> — <i>to the exercise</i> in "
   "the chapter before, or <i>skip the exercise and read on</i>. Below them you see what the "
   "chapter is about.<br><br><b>What opens a chapter.</b> Solving the exercise before it, answering "
   "it wrongly, or skipping it. All three count as <i>answered</i>. A wrong answer does not hold "
   "you back; you can come back and try again at any time.<br><br><b>What a lock is not.</b> It is "
   "not an assessment. Nothing is submitted, and no one is told. The lock exists to stop you from "
   "arriving at chapter 6 without chapter 3, not to find out whether you did.<br><br><b>Why bother, "
   "then?</b> Because a notebook offers no natural resistance: you can scroll to the end of "
   "anything. Where every idea builds on the one before, a checkpoint every few pages is the "
   "cheapest way to tell <i>you</i> — not your lecturer — that something did not "
   "land.<br><br><b>Reading only.</b> Under <i>Settings</i> — or on the digiChemJN website — you "
   "can switch the exercises off. Then every chapter is open from the start.<br><br><b>Without an "
   "account</b> there are no locks at all: every chapter is open, and there is no <i>Skip</i>. "
   "Locks, <i>Skip</i> and the marks in Contents come with an account, and in Jupyter with the "
   "downloaded file."))

def _render_c04(solved=3):
    n = 8
    fig, ax = fixed_canvas(figsize=(7.4, 3.4), left=.03, right=.97, top=.90, bottom=.06)
    ax.set_xlim(0.3, n + 0.7); ax.set_ylim(0.6, 3.8); ax.axis("off")
    ax.plot([1, n], [2.2, 2.2], color=PAL["ghost"], lw=3, zorder=1, alpha=.6)
    if solved >= 1:
        ax.plot([1, min(solved + 1, n)], [2.2, 2.2], color=PAL["sum"], lw=3.4, zorder=2)
    for i in range(1, n + 1):
        if i <= solved:
            ax.add_patch(plt.Circle((i, 2.2), .34, facecolor=PAL["sum"], edgecolor=PAL["sum"], lw=2.6, zorder=3))
            ax.text(i, 2.2, "✓", fontsize=13, ha="center", va="center", zorder=4, color=PLOT_INK, fontweight="bold")
        elif i == solved + 1:
            ax.add_patch(plt.Circle((i, 2.2), .34, facecolor="none", edgecolor=PAL["sum"], lw=2.6, zorder=3))
            ax.text(i, 2.2, "▶", fontsize=12.5, ha="center", va="center", zorder=4, color=PLOT_INK)
        else:
            ax.add_patch(plt.Circle((i, 2.2), .34, facecolor="none", edgecolor=PAL["ghost"], lw=1.6, zorder=3))
        ax.text(i, 1.35, "%d" % i, fontsize=13, ha="center", color=PLOT_INK)
    ax.text((n + 1) / 2, 3.45, "%d of %d answered — chapter %d is open" % (solved, n, min(solved + 1, n)),
            fontsize=13, ha="center", color=PLOT_INK)
    return fig

def _read_c04(solved=3):
    return readout([(_nbL("answered", "beantwortet"), "%d" % solved),
                    ("open now", "%d" % min(solved + 1, 8)),
                    ("still locked", "%d" % max(0, 8 - solved - 1)),
                    ("can always go on", "yes: skip")])

viz = [viz_intro_box("",
    "Eight chapters and one moving frontier. Move <b>answered</b> and watch the green line follow and the "
    "open chapter sit one step ahead of it. Contents shows the same for the notebook you are in: "
    "<i>done</i>, <i>you are here</i>, <i>still locked</i>.")]
viz += slider_plot(_render_c04, {"solved": IntSlider(value=3, min=0, max=8, step=1,
                                                     description=_nbL("answered", "beantwortet"))},
                   readout_fn=_read_c04)

def _ans_c04(idx, label):
    if idx == 1:
        return True, ("Correct. Skipping answers the exercise, so the next chapter opens — and Contents "
                      "keeps the mark, so you can find it again later.")
    if idx == 0:
        return False, ("No — an exercise you cannot leave is a trap. Read again what opens a chapter.")
    if idx == 2:
        return False, ("Nothing is reported to anybody. The mark is a note for you.")
    return False, ("Skipped is not solved: the exercise keeps its mark as skipped. But the next chapter "
                   "opens.")

practice = [
  exercise_box("", taskline(
    ("<b>Read “What opens a chapter” above.</b> Then answer: with an account, what happens after you "
     "skip an exercise?"))),
  choice_answer("After skipping an exercise …",
    ["… nothing; the next chapter stays locked until I solve it.",
     "… the next chapter opens, and the skipped one stays marked so I can return to it.",
     "… the skip is reported to my lecturer as a gap.",
     "… it counts as solved."],
    _ans_c04, task="t4", answer=lambda: 1),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t4", [
    "Skipping is one of the two ways a locked chapter opens. What would a Skip button be for if it changed nothing?",
    ("After a skip the exercise does not count as solved, but it keeps a mark in Contents. Nobody but "
     "you sees it."),
  ], forbid=("… the next chapter opens, and the skipped one stays marked so I can return to it.",)),
]

interp = interpretation_box(
  "A lock you can always pass is a <b>pace</b>, not a gate. Read it as a message from the notebook to you "
  "— <i>this next part assumes the last one</i> — and the feature does what it was built for. Read it as "
  "a grade and you will only resent a document that has no opinion about you at all.")

build_chapter(4, "Locks: pacing, not grading", figure="The open chapter moves with you", info=info,
              intro=_intro, viz=viz, practice=practice, interp=interp, task="t4", locked_by="t3")
