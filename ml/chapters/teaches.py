# R5 (23.11.2026): the paragraph under the table says what THIS notebook asks (was the Vorlage's:
# "the physics", "every exercise has a code fold").
# The goals are declared in _setup_cx.py (register_goals) — one source for
# this table, the OER record and the title card (R2 · 15, Inhalt A).
_rows = goals_table_html()

build_chapter(None, "What you will be able to do", icon="🎯", chapter_open=False,
    info=note_box(
      "After working through this notebook, you can:"
      "<table style='border-collapse:collapse;margin:12px auto 0'>%s</table>"
      "<div style='margin-top:14px;font-size:.93em'>The chapters below work towards these "
      "objectives, one step at a time.<br><br>"
      "<b>Programming is part of this notebook, and nothing depends on it.</b> This is a <i>%s</i> "
      "notebook: besides the concepts and the critical check, the objectives include writing the "
      "formulas in a few lines of Python. Six chapters have a coding exercise with a check, a tip and "
      "a solution. Every chapter is open without them, and nothing is graded.</div>"
      % (_rows, PROFILE["label"]),
      grey=True))
