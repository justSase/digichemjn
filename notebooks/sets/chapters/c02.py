_intro = (
  "Two sets can be combined in four ways; each operation is defined by a condition on the elements" + cite(1) + ". The <b>intersection</b> contains the elements that are in both sets, the <b>union</b> those in at least one, the <b>difference</b> those in A but not in B. The <b>complement</b> contains the elements that are not in A; for this the universal set must be given.")

info = concept_box(_intro,
    [r"$A \cap B = \{x \mid x \in A \wedge x \in B\}$",
    r"$A \cup B = \{x \mid x \in A \vee x \in B\}$"],
    variables=[("A ∩ B", "intersection — the elements in both"),
               ("A ∪ B", "union — the elements in at least one"),
               ("M \\ A", "relative complement — in M but not in A"),
               ("Aᶜ", "absolute complement, Aᶜ = {x | x ∉ A} — everything outside A"),
               ("A ∩ B = ∅", "A and B are called disjoint")],
    extra_html=(
      "<div style='max-width:800px;margin:14px auto 0;text-align:justify;line-height:1.6'>"
      "The definitions use two logical operators: <b>∧</b> means <i>and</i>, <b>∨</b> means <i>or</i>. The rules in chapter 4 can therefore be proved with logic.<br><br>In mathematics ∨ is the <b>inclusive</b> or. "
      + imath(r"x \in A \vee x \in B") + " is true when x is in both, which is why "
      + imath(r"A \cap B") + " is part of " + imath(r"A \cup B") + " . In everyday language <i>or</i> often has the exclusive meaning, the symbol ∨ never does.</div>"))


def _render_c02(shift=0.55, op=0):
    """Two discs; the answer to the chosen question is filled in."""
    fig, ax = fixed_canvas(figsize=(6.6, 3.7), left=.03, right=.99, top=.96, bottom=.03)
    ax.set_xlim(-1.9, 1.9); ax.set_ylim(-1.05, 1.05)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    for sp in ax.spines.values():
        sp.set_visible(False)
    import matplotlib.path as mpath
    import matplotlib.patches as mpatches
    d = float(shift)
    r = 0.72
    op = int(op)
    # the surrounding set M
    ax.add_patch(mpatches.Rectangle((-1.82, -0.98), 3.64, 1.96, fill=False,
                                    ec=PLOT_INK, lw=1.2, ls=(0, (5, 4))))
    ax.text(-1.62, 0.76, "M", ha="center", va="center", fontsize=12, color=PLOT_INK, fontweight="bold")
    th = np.linspace(0, 2 * np.pi, 400)
    ax_ = -d, 0.0
    bx_ = d, 0.0
    # what gets filled, drawn by clipping one disc against the other
    cA = mpatches.Circle(ax_, r, transform=ax.transData)
    cB = mpatches.Circle(bx_, r, transform=ax.transData)
    fillc = PAL["sum"]
    if op == 0:                                   # A ∩ B
        p = mpatches.Circle(ax_, r, color=fillc, alpha=.55, lw=0)
        ax.add_patch(p); p.set_clip_path(cB)
    elif op == 1:                                 # A ∪ B
        for c in (ax_, bx_):
            ax.add_patch(mpatches.Circle(c, r, color=fillc, alpha=.45, lw=0))
    elif op == 2:                                 # A \ B
        p = mpatches.Circle(ax_, r, color=fillc, alpha=.55, lw=0)
        ax.add_patch(p)
        ax.add_patch(mpatches.Circle(bx_, r, color="white", alpha=1.0, lw=0, zorder=2))
    else:                                         # Aᶜ  (inside M, outside A)
        ax.add_patch(mpatches.Rectangle((-1.82, -0.98), 3.64, 1.96,
                                        color=fillc, alpha=.35, lw=0))
        ax.add_patch(mpatches.Circle(ax_, r, color="white", alpha=1.0, lw=0, zorder=2))
    # the outlines always on top, so the two sets stay readable whatever is filled
    ax.plot(ax_[0] + r * np.cos(th), r * np.sin(th), color=PAL["z2"], lw=2.0, zorder=3)
    ax.plot(bx_[0] + r * np.cos(th), r * np.sin(th), color=PAL["z"], lw=2.0, zorder=3)
    ax.text(ax_[0] - 0.36, 0.34, "A", ha="center", va="center", fontsize=13, color=PAL["z2"], fontweight="bold", zorder=4)
    ax.text(bx_[0] + 0.36, 0.34, "B", ha="center", va="center", fontsize=13, color=PAL["z"], fontweight="bold", zorder=4)
    return fig


_OPNAME = ["A ∩ B", "A ∪ B", "A \\ B", "Aᶜ"]
_OPSAY = ["in both", "in at least one", "in A but not in B", "everything in M outside A"]


def _read_c02(shift=0.55, op=0):
    op = int(op)
    d = float(shift)
    disj = "yes — A ∩ B = ∅" if d >= 0.72 else "no"
    return readout([(_nbL("filled", "gefärbt"), _OPNAME[op]),
                    (_nbL("meaning", "Bedeutung"), _OPSAY[op]),
                    (_nbL("overlap", "Überlapp"), "%.0f %%" % (max(0.0, 1 - d / 0.72) * 100)),
                    ("disjoint?", disj)])


viz = [viz_intro_box("",
    "Choose the operation and change the distance between the two sets. The <b>union</b> always contains the overlap, in accordance with the inclusive <i>or</i>. If the discs no longer overlap, the intersection is <b>∅</b>: the sets are <i>disjoint</i>.")]
viz += slider_plot(_render_c02,
                   {"op": IntSlider(value=0, min=0, max=3, step=1, description=_nbL("operation", "Verknüpfung")),
                    "shift": FloatSlider(value=0.55, min=0.0, max=0.95, step=0.05,
                                         description=_nbL("apart", "Abstand"))},
                   readout_fn=_read_c02, plan="mg2")

_A, _B, _M = TV["A"], TV["B"], TV["M"]
_inter = sorted(set(_A) & set(_B))
_union = sorted(set(_A) | set(_B))
_diff = sorted(set(_A) - set(_B))

practice = [
  exercise_box("", taskline("<b>Your personal sets are A = " + setstr(_A)
               + " and B = " + setstr(_B) + ", inside M = " + setstr(_M) + ".</b>")
      + "<div>Determine the number of elements of these three sets:</div>"
      + "<div style='margin-top:8px'><b>#(A ∩ B)</b>, <b>#(A ∪ B)</b> and <b>#(A \\ B)</b>.</div>"
      + "<div style='margin-top:10px'>Check your result with "
        + imath(r"\#\,(A\cup B) = \# A + \# B - \#\,(A\cap B)") + ". The shared elements are contained in both numbers and are therefore subtracted once.</div>"),
  numeric_answer([("inter", "#(A ∩ B) ="), ("union", "#(A ∪ B) ="), ("diff", "#(A \\ B) =")],
                 lambda v: _ans_t2(v), task="t2", columns=3,
                 answer=lambda: {"inter": len(_inter), "union": len(_union), "diff": len(_diff)},
                 wrong=lambda: [
                   ("inter", len(_union), "That is A ∪ B: everything in at least one of the sets. A ∩ B keeps only what is in both."),
                   ("inter", len(_M) - len(_inter), "You counted what is outside. A ∩ B holds the elements that are in A and in B."),
                   ("inter", len(_diff), "Those are the elements that are only in A. A ∩ B holds the ones that are in B as well."),
                   ("union", len(_A) + len(_B), "That is #A + #B. The shared elements are counted twice there, but the union has each of them once."),
                   ("union", len(_A) + len(_B) - 2 * len(_inter), "The shared elements are missing now. They belong to the union, once each."),
                   ("union", len(_inter), "That is A ∩ B, the shared elements. A ∪ B holds everything that is in at least one of the sets."),
                   ("diff", len(set(_B) - set(_A)), "That is B \\ A. The order matters: A \\ B starts from A and takes out what is in B."),
                   ("diff", len(_A), "That is all of A. The elements that are in B too have to go."),
                   ("diff", len(_inter), "Those are the elements in both sets. A \\ B is what is left of A without them."),
                 ]),
  # R5 (23.11.2026): hints in two steps (the idea, then the working), as in Complex/Modeling; forbid = the answer
  hint_steps("t2", lambda: [
    "A ∩ B holds what is in both sets, A ∪ B what is in at least one of them (each element once), and the third count what is in A but not in B. Go through A element by element and ask each time: is it also in B?",
    "A has %d elements and B has %d. Mark the elements of A that also appear in B: they make A ∩ B, and the rest of A makes the third count. For the union use #(A ∪ B) = #A + #B − #(A ∩ B)." % (len(set(_A)), len(set(_B))),
  ], forbid=lambda: (len(_inter), len(_union), len(_diff))),
  code_fold("def counts(A, B):\n"
            "    # three counts: A and B,\n"
            "    # A or B, A without B\n"
            "    return (..., ..., ...)\n",
            lambda g: _check_t2(g), task="t2", locked_by="t1",
            solution="def counts(A, B):\n"
                     "    A, B = set(A), set(B)\n"
                     "    return (len(A & B), len(A | B), len(A - B))\n"),
]


def _ans_t2(v):
    want = {"inter": len(_inter), "union": len(_union), "diff": len(_diff)}
    for k, lab in (("inter", "#(A ∩ B)"), ("union", "#(A ∪ B)"), ("diff", "#(A \\ B)")):
        if abs(v[k] - want[k]) > tol():
            if k == "inter":
                return False, "Go through A element by element and keep only those also in B."
            return False, "%s is not right yet — count the elements one at a time." % lab
    return True, ("Correct: %d in both, %d in the union, %d in A alone — and %d + %d − %d = %d "
                  "checks out." % (len(_inter), len(_union), len(_diff),
                                   len(_A), len(_B), len(_inter), len(_union)))


def _check_t2(g):
    f = g.get("counts")
    if not callable(f):
        return False, "Define a function called counts(A, B) that returns a tuple."
    trials = [([1, 2, 3, 4, 5], [4, 5, 6]), ([1, 2], [1, 2]), ([1, 2], [5, 6]), ([], [1]), (_A, _B)]
    for A, B in trials:
        try:
            out = f(list(A), list(B))
        except Exception as e:
            return False, "counts(%r, %r) raised %r." % (A, B, e)
        bad = _shape(out, ("#(A ∩ B)", "#(A ∪ B)", "#(A \\ B)"))
        if bad:
            return False, bad
        out = tuple(_whole(x) for x in out)
        sA, sB = set(A), set(B)
        want = (len(sA & sB), len(sA | sB), len(sA - sB))
        if tuple(out) == want:
            continue
        if sorted(out) == sorted(want):
            return False, "The three counts are right, but in the wrong order. Return ∩ first, then ∪, then A \\ B."
        if out[0] != want[0]:
            return False, "The first value is not right for A=%r, B=%r. A ∩ B holds only what is in both. In Python & does that for two sets." % (A, B)
        if out[1] != want[1]:
            if out[1] == len(A) + len(B):
                return False, "Your union counts the shared elements twice. Turn the lists into sets first, or take the shared ones off once."
            if out[1] == len(sA ^ sB):
                return False, "Your union leaves the shared elements out. In Python | is the union, ^ is only what is in exactly one set."
            return False, "The second value is not right for A=%r, B=%r. A ∪ B holds everything that is in at least one of them." % (A, B)
        if out[2] == len(sB - sA):
            return False, "Your last value is B \\ A. The order matters: take B out of A."
        if out[2] == len(sA):
            return False, "Your last value is all of A. Take out the elements that are in B too."
        return False, "The last value is not right for A=%r, B=%r. A \\ B is A without the elements of B." % (A, B)
    return True, "Correct on the overlapping, identical, disjoint and empty cases."


interp = interpretation_box(
  "The subtraction in " + imath(r"\#\,(A\cup B)=\# A+\# B-\#\,(A\cap B)") + " corrects a double count: <b>the shared elements are subtracted once</b>. In probability theory the same correction applies to 'A or B': " + imath("P(A)+P(B)-P(A\\cap B)") + ". The simple sum is correct only if the two events are disjoint, that is, cannot occur together.")

build_chapter(2, "Intersection, union, difference, complement", figure="Two sets and their overlap",
              info=info, viz=viz, practice=practice, interp=interp, locked_by="t1", task="t2")
