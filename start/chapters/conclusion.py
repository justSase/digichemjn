# R5 (22.11.2026, Werkstatt R5-Notebooks) — ONE CHAPTER "CONCLUSION", as in Complex (E21.13): the rules on one
# screen, the terms (the reading window takes its glossary from this table) and the limits of the format. Replaces
# summary.py, glossary.py and remarks.py, which described the Lab document (rail, folds, toolbar).
_rules = [
 ("two cells", "a start line and one code cell; run the cell and the reading window opens"),
 ("one chapter", "key message · idea with formula · figure · exercise · takeaway"),
 ("Check", "says under each box whether it is right, and often what kind of mistake it looks like"),
 ("hints", "in steps, opened by you; the solution comes after the last one"),
 ("Skip / Show solution", "with an account: both open the next chapter, and the exercise counts as skipped"),
 ("a lock", ("with an account: opens when the exercise before is answered (solved, wrong or skipped); without "
             "one, every chapter is open")),
 ("Contents · Search · Settings", "at the top on a laptop, in the bar at the bottom on a phone"),
 ("progress", ("without an account: until you reload; with an account: kept on the website; in Jupyter: in this "
               "browser, the progress code carries it")),
]
_terms = [
 ("reading window", "the page in which you read a notebook: one chapter per page, with Contents, Search and Settings"),
 ("package", "the finished notebook inside the code cell: text, figures and exercises, built in advance"),
 ("key message", "the short note at the top of a chapter"),
 ("the takeaway", "the paragraph at the end of a chapter that says what it was for"),
 ("lock", "a chapter waits until the exercise before it is answered; a pace, not a grade"),
 ("progress code", "a block of text that holds your record, to paste into another browser"),
 ("seed", "the number your personal exercise values are drawn from"),
 ("CC BY-SA 4.0", "the licence: reuse and change it freely, credit the source, share alike"),
]
def _table(rows, pad):
    return ("<table style='border-collapse:collapse;margin:12px auto 0'>%s</table>" % "".join(
        "<tr><td style='padding:%s 16px %s 0;vertical-align:top;white-space:nowrap'><b>%s</b></td>"
        "<td style='padding:%s 0'>%s</td></tr>" % (pad, pad, a, pad, b) for a, b in rows))
build_chapter(None, "Conclusion", icon="📋", chapter_open=False, anchor="conclusion",
  info=note_box("Everything on one screen:" + _table(_rules, "5px")),
  body=[note_box("<b>Glossary</b>" + _table(_terms, "4px")),
        note_box(
    "<b>What the format cannot do.</b> A lock that can always be passed does not stop anyone who wants to skip "
    "ahead — it only tells you that the next part assumes the last one. The checks travel with the notebook, so "
    "whoever looks for the answers can find them; the checks are for learning, not for marking. Without an "
    "account your progress stays in one browser, and clearing the site data starts it from zero. And a figure "
    "with sliders shows precomputed steps where no Python is available: the values between the steps are the "
    "nearest ones" + cite(1) + ".", grey=True),
        warn_box(
    "<b>The locks in this notebook set your pace; they are not an assessment.</b> Treat Contents as a note to "
    "yourself about what to revisit."),
        warn_box(
    "<b>Your numbers are not your neighbour's.</b> The exercise values are drawn from your seed. Quote the seed "
    "when you ask someone about a result" + cite(6) + ".")])
