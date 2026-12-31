# n2 (27.12.2026): a short conclusion; the reader takes its glossary from the table.
_terms = [
 ("absorbance", "a number that says how much light a solution absorbs; at A = 1 a tenth of the light gets through"),
 ("cuvette", "a small clear vessel for the solution that the light passes through"),
 ("molar absorption coefficient", "how strongly a substance absorbs at one wavelength; symbol ε"),
 ("path length", "the way the light travels inside the solution; symbol d"),
 ("photometer", "an instrument that measures how much light a solution lets through"),
]
_table = ("<table style='border-collapse:collapse;margin:12px auto 0'>%s</table>" % "".join(
    "<tr><td style='padding:4px 16px 4px 0;vertical-align:top;white-space:nowrap'><b>%s</b></td>"
    "<td style='padding:4px 0'>%s</td></tr>" % r for r in _terms))
build_chapter(None, "Conclusion", icon="📋", chapter_open=False, anchor="conclusion",
  info=conclusion(
    ["The absorbance of a solution is the product of the molar absorption coefficient, the concentration and the path length. "
     "With this formula you predict what a photometer shows, and you find an unknown concentration from a measurement."],
    context="The law holds for light of one wavelength and for dilute, clear solutions" + cite(1) + "."),
  body=[note_box("<b>Glossary</b>" + _table)])
