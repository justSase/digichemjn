# n2 (27.12.2026): the introduction is a guided tour (toolkit/reader/js/reader/19-tour.js); its chapters are short,
# real content to try things on. Chapter 1: text, formula, two glossary words.
info = concept_box(
  "A coloured solution absorbs light. The more dye the light meets on its way through the cuvette, the less of it comes "
  "out on the other side. The absorbance measures this. The law of Lambert and Beer says what it depends on" + cite(1) + ".",
  r"$A = \varepsilon \cdot c \cdot d$",
  variables=[("A", "absorbance, a number without a unit"), ("ε", "molar absorption coefficient: how strongly the dye absorbs"),
             ("c", "concentration of the dye"), ("d", "path length: how thick the cuvette is inside")])

interp = interpretation_box("Twice the concentration or twice the path length: the absorbance doubles.")

build_chapter(1, "Colour and concentration", info=info, interp=interp)
