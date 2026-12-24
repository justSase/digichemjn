# R5 (22.11.2026, Werkstatt R5-Notebooks) — rewritten for the reading window: the progress code is under Display
# (no 👤 chip, no toolbar, no statistics badge); with a digi account the progress is kept by the app on every device
# (protokoll-app-leser.md: digiFortschritt). "No server at all" is no longer true for the app, so it says which.
_intro = note_box(
  ("Without an account nothing is kept and nothing is sent anywhere; with an account the digiChemJN "
   "website keeps your progress. This chapter explains the three cases — and how to take your "
   "progress to another device."))

info = note_box(
  ((((("<b>Without an account</b> on the digiChemJN website you can read, check and open the hints, but "
       "nothing is kept: a result lasts until you reload the page.<br><br><b>With an account</b> the "
       "website keeps your progress for you, on all your devices, and your courses are there too. The "
       "progress code is then not needed.<br><br><b>In Jupyter</b>, with the downloaded file, each time "
       "you answer an exercise the reading window writes a small record into this browser's own "
       "storage: which exercises you solved, skipped or answered wrongly, where you stopped reading, "
       "and the notebook's name. It is the same place a website keeps the fact that you closed its "
       "cookie banner. No request leaves your computer.<br><br><b>What follows from that.</b> The "
       "record belongs to <i>this browser on this device</i>. Another browser, a private window, "
       "another laptop or cleared site data all start from zero.<br><br><b>The progress code.</b> Where "
       "your record lives in the browser, <i>Settings</i> show a short block of text that holds your "
       "record. Copy it, paste it into the same box on another device, and your progress is there. It "
       "is not a login: nothing expires, and anyone you give it to gets your progress — a good reason "
       "not to treat it as a password, and a better reason for nobody to grade with it."))))))

_WK = np.arange(0, 9)
_SOLVED = np.round(np.linspace(0, 26, 9))
_SKIPPED = np.round(np.linspace(0, 7, 9)) * (_WK % 3 != 0)
_WRONG = np.round(np.linspace(0, 3, 9))

def _render_c06(week=4):
    fig, ax = fixed_canvas(figsize=(7.4, 3.8), left=.11, right=.97, top=.92, bottom=.20)
    theme_axes(ax)
    ax.set_xlim(-.6, 8.6); ax.set_ylim(0, 40)
    k = int(week)
    # matplotlib takes ONE alpha per call: the other weeks faded, the chosen week drawn again at full strength
    ax.bar(_WK, _SOLVED, color=PAL["sum"], width=.62, label="solved", alpha=.32)
    ax.bar(_WK, _SKIPPED, bottom=_SOLVED, color=PAL["warn"], width=.62, label="skipped", alpha=.32)
    ax.bar(_WK, _WRONG, bottom=_SOLVED + _SKIPPED, color=PAL["z"], width=.62, label="not solved yet", alpha=.32)
    ax.bar([k], [_SOLVED[k]], color=PAL["sum"], width=.62)
    ax.bar([k], [_SKIPPED[k]], bottom=[_SOLVED[k]], color=PAL["warn"], width=.62)
    ax.bar([k], [_WRONG[k]], bottom=[_SOLVED[k] + _SKIPPED[k]], color=PAL["z"], width=.62)
    ax.set_xlabel("week of the course"); ax.set_ylabel("exercises")
    theme_legend(ax, loc="upper left", fontsize=12.5)
    return fig

def _read_c06(week=4):
    k = int(week)
    return readout([(_nbL("week", "Woche"), "%d" % k), (_nbL("solved", "gelöst"), "%d" % _SOLVED[k]),
                    (_nbL("skipped", "übersprungen"), "%d" % _SKIPPED[k]), ("not solved yet", "%d" % _WRONG[k])])

viz = [viz_intro_box("",
    "An invented term, week by week. <b>The three numbers are kept apart on purpose.</b> Fold them into one "
    "percentage and the amber part disappears — and with it the only part of the picture that tells you "
    "what to go back to. Contents shows the same for the notebook you are in.")]
viz += slider_plot(_render_c06, {"week": IntSlider(value=4, min=0, max=8, step=1,
                                                   description=_nbL("week", "Woche"))},
                   readout_fn=_read_c06)

def _ans_c06(idx, label):
    if idx == 2:
        return True, ("Correct. It is a copyable record, nothing more — which is why it can be carried, and "
                      "why it must never be used to grade anyone.")
    if idx == 0:
        return False, ("It does not identify you, and nothing expires.")
    if idx == 1:
        return False, ("The code sends nothing by itself. It moves only when you copy and paste it.")
    return False, ("The notebook file never changes when you answer; it is the same file for everyone.")

practice = [
  exercise_box("", taskline(
    "<b>Read “The progress code” above.</b> Then answer: what is that block of text?")
    + "<div>You can answer from this chapter, with or without an account.</div>"),
  choice_answer("The progress code is …",
    ["… a login that identifies me to the course.",
     "… a link that uploads my results when I click it.",
     "… a copyable record of my answers, which I move between browsers by hand.",
     "… stored inside the notebook file, so it travels with the document."],
    _ans_c06, task="t6", answer=lambda: 2),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t6", [
    "Read the paragraph on the progress code again: is it a password, a link, or text you can copy?",
    ("Where the record lives in the browser, nothing leaves your computer. So how could your answers "
     "reach another browser? Only if you carry them there yourself."),
  ], forbid=("… a copyable record of my answers, which I move between browsers by hand.",)),
]

interp = interpretation_box(
  ("No account means no account to lose and nothing you type leaving your computer — and, "
   "unavoidably, no automatic copy on your other devices. The progress code is the smallest bridge "
   "across that gap: a piece of text you carry yourself. An account on the digiChemJN website is "
   "the larger bridge, when you want it."))

build_chapter(6, "Where your progress lives", figure="Solved, skipped, not solved yet", info=info,
              intro=_intro, viz=viz, practice=practice, interp=interp, task="t6", locked_by="t5")
