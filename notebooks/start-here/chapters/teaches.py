# The goals are declared in _setup.py (register_goals): one source for this table, the OER record and the title card.
_rows = goals_table_html()

build_chapter(None, "What you will be able to do", icon="🎯", chapter_open=False,
    info=note_box("After this notebook you can:<table style='border-collapse:collapse;margin:12px auto 0'>%s</table>" % (_rows,),
      grey=True))
