# R5 (22.11.2026, Werkstatt R5-Notebooks) — NEW: the old chapter 5 explained the rail, the marker and the two
# sliders of the Lab panel, none of which exists in the reading window (R4). It now explains what does: the head
# (Contents · Search · Display), Contents with the parts and the state of each chapter, the notes beside the text,
# and how the window rearranges itself on a phone (bar at the bottom, ≤ 760 px; contents beside the text > 1180 px —
# the breakpoints of toolkit/css/15-reader.css).
_intro = note_box(
  ("The reading window has three controls: <b>Contents</b>, <b>Search</b> and <b>Settings</b>. This "
   "chapter shows what each one does and how the window changes on a small screen."))

info = note_box(
  ("<b>Contents</b> lists every chapter with its parts — text, figure, exercise, coding exercise, "
   "end of chapter — and its state: <i>done</i>, <i>you are here</i> or <i>still locked</i>. Click "
   "a part and the window goes there. On a wide screen the contents stay beside the text; on a "
   "narrower one they open from the button.<br><br><b>Search</b> finds a word anywhere in the "
   "notebook (key <b>/</b>). <b>Esc</b> closes what is open, and the arrow keys <b>← →</b> turn to "
   "the previous or next chapter.<br><br><b>Settings</b> (top right) hold which exercises you see, "
   "the language, a reset and — where your progress is kept in this browser — your progress code. "
   "Dark or light follows your device. On the digiChemJN website you set these on the website "
   "instead.<br><br><b>Notes.</b> Sources and terms from the glossary appear as notes. When the "
   "text area has room (about 1 010 px), they stand in the margin beside the line they belong to; "
   "otherwise they open under the line when you tap them.<br><br><b>On a phone</b> the three "
   "controls move into a bar at the bottom, where your thumb is. The bar slides away while you read "
   "down and comes back as soon as you scroll up."))

_LW = (760, 1180, 1010)    # the reading window's breakpoints (15-reader.css; 1010 = container width for margin notes)

def _rand_c05(w):
    """Margin notes: the text area (window minus the contents column on a wide screen) is ≥ 1010 px."""
    return (w - (280 if w > _LW[1] else 80)) >= _LW[2]

def _render_c05(width=1366):
    w = float(width)
    phone, wide = w <= _LW[0], w > _LW[1]
    fig, ax = fixed_canvas(figsize=(7.4, 4.4), left=.02, right=.98, top=.97, bottom=.03)
    ax.set_xlim(0, 1700); ax.set_ylim(0, 1000); ax.axis("off")
    x0 = (1700 - w) / 2.0
    h = 940 if not phone else 960
    y0 = 1000 - h - 10
    ax.add_patch(plt.Rectangle((x0, y0), w, h, fill=False, edgecolor=PLOT_INK, lw=1.6, zorder=2))
    # the head
    kopf = 70
    ax.add_patch(plt.Rectangle((x0, y0 + h - kopf), w, kopf, facecolor=PAL["z2"], alpha=.18,
                               edgecolor="none", zorder=1))
    if phone:
        ax.text(x0 + w / 2, y0 + h - kopf / 2, "title", fontsize=13, ha="center", va="center", color=PLOT_INK)
    else:
        ax.text(x0 + 20, y0 + h - kopf / 2, "title", fontsize=13, va="center", color=PLOT_INK)
        ctrl = ("Search · Settings" if wide else "Contents · Search · Settings")
        ax.text(x0 + w - 20, y0 + h - kopf / 2, ctrl, fontsize=13, ha="right", va="center", color=PLOT_INK,
                fontweight="bold")
    # contents column (wide only)
    tx0, tx1 = x0 + 30, x0 + w - 30
    if wide:
        ax.add_patch(plt.Rectangle((x0 + 10, y0 + 120), 250, h - kopf - 140, facecolor=PAL["sum"], alpha=.16,
                                   edgecolor="none", zorder=1))
        ax.text(x0 + 135, y0 + h - kopf - 60, "Contents", fontsize=13, ha="center", color=PLOT_INK, fontweight="bold")
        tx0 = x0 + 300
    rand = _rand_c05(w)
    if rand:
        tx1 = x0 + w - 300
        ax.add_patch(plt.Rectangle((tx1 + 30, y0 + h - kopf - 330), 230, 200, facecolor=PAL["warn"], alpha=.16,
                                   edgecolor="none", zorder=1))
        ax.text(tx1 + 145, y0 + h - kopf - 230, "note", fontsize=13, ha="center", va="center", color=PLOT_INK)
    # the text lines
    ys = np.arange(y0 + h - kopf - 70, y0 + (150 if phone else 60), -48)
    for k, y in enumerate(ys):
        ax.plot([tx0, tx1 - (0 if k % 4 else 60)], [y, y], color=PLOT_INK, lw=3.2, alpha=.30, solid_capstyle="round")
    if not rand:
        ax.text(tx0, ys[min(5, len(ys) - 1)] - 26, "note under the line (tap)", fontsize=12.5, color=PLOT_INK,
                style="italic")
    if phone:
        ax.add_patch(plt.Rectangle((x0, y0), w, 90, facecolor=PAL["z2"], alpha=.24, edgecolor="none", zorder=3))
        ax.text(x0 + w / 2, y0 + 45, "Contents · Search · Settings", fontsize=13, ha="center", va="center",
                color=PLOT_INK, fontweight="bold", zorder=4)
    return fig

def _read_c05(width=1366):
    w = int(width)
    lay = "phone" if w <= _LW[0] else ("wide" if w > _LW[1] else "medium")
    return readout([(_nbL("window", "Fenster"), "%d px" % w), (_nbL("layout", "Anordnung"), {"phone": _nbL("phone", "Handy"), "wide": _nbL("wide", "breit"), "medium": _nbL("medium", "mittel")}[lay]),
                    (_nbL("controls", "Bedienung"), "bar at the bottom" if lay == "phone" else "head at the top"),
                    (_nbL("contents", "Inhalt"), "beside the text" if lay == "wide" else "behind a button"),
                    (_nbL("notes", "Notizen"), "in the margin" if _rand_c05(w) else "under the line")])

viz = [viz_intro_box("",
    "The same page at different window widths. Move <b>width</b> from a laptop down to a phone and watch "
    "where the controls, the contents and the notes go. Nothing disappears: each part moves to the place "
    "where it still fits.")]
viz += slider_plot(_render_c05, {"width": IntSlider(value=1366, min=360, max=1600, step=10,
                                                    description=_nbL("width", "Breite"))},
                   readout_fn=_read_c05)

_OPTS5 = ["in the bar at the bottom of the screen",
          "in the top right corner, as on a laptop",
          "in the margin beside the text",
          "only on the digiChemJN website"]

def _ans_c05(idx, label):
    if idx == 0:
        return True, ("Correct. On a phone the controls sit at the bottom, where your thumb is, and the bar "
                      "comes back whenever you scroll up.")
    if idx == 1:
        return False, ("On a laptop, yes. Move the slider below 760 px and look again.")
    if idx == 2:
        return False, ("The margin holds the notes on a wide screen — and a phone has no margin at all.")
    return False, ("The figure shows the reading window itself, with or without the website.")

practice = [
  exercise_box("", taskline(
    ("<b>Move the slider of the figure to the width of a phone (about 390 px), then answer:</b> where "
     "does the figure put Contents, Search and Settings on a phone?"))),
  choice_answer("On a phone, Contents, Search and Settings are …", _OPTS5, _ans_c05, task="t5",
                answer=lambda: 0),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t5", [
    "Use the slider of the figure: set it to about 390 px and look where the three buttons go.",
    "On a phone your thumb reaches the lower edge of the screen most easily. This chapter says where the reader puts its buttons for that reason.",
  ], forbid=("in the bar at the bottom of the screen",)),
]

interp = interpretation_box(
  "A window that shrinks by squashing becomes hard to read at every size. One that moves each part to "
  "where it still fits stays readable on a phone and on a projector alike — and the controls stay where "
  "your hand already is.")

build_chapter(5, "Contents, search and settings", figure="One page at three widths", info=info,
              intro=_intro, viz=viz, practice=practice, interp=interp, task="t5", locked_by="t4")
