# R5 (22.11.2026, Werkstatt R5-Notebooks) — ONE CHAPTER "CONCLUSION", as in Complex (E21.13): what summary.py,
# glossary.py, remarks.py and setup.py said that a reader still needs — the rules on one screen, the terms, the
# source of the content, and the remarks as red notes (E19.8: a remark sits where it qualifies; the general ones
# here). The seed itself is in the ⚙ drawer; "runs entirely in your browser (JupyterLite / Pyodide)" went with
# setup.py — it is not true in JupyterLab on a server.
_rules = [
 ("a set", "an amount of elements; the only question it answers is in / not in"),
 ("∈ ∉ ⊂ ∅", "member, not a member, subset, the empty set"),
 ("# A", "cardinality — how many elements (also written |A|)"),
 ("2ⁿ", "the number of subsets of an n-element set: in or out, independently"),
 ("A ∩ B", "in both;  A ∩ B = ∅ means A and B are disjoint"),
 ("A ∪ B", "in at least one — the inclusive or, so the overlap is kept"),
 ("M \\ A", "in M but not in A;  Aᶜ = {x | x ∉ A}"),
 ("#(A∪B)", "= #A + #B − #(A∩B): count, then remove what was counted twice"),
 ("M₁ × M₂", "all ordered pairs (a, b);  #M = #M₁ · #M₂"),
 ("De Morgan", "(A∪B)ᶜ = Aᶜ ∩ Bᶜ  and  (A∩B)ᶜ = Aᶜ ∪ Bᶜ — a complement swaps ∪ and ∩"),
 ("ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ", "counting → subtraction → division → no gaps"),
 ("(a,b) vs [a,b]", "the bracket says whether the endpoint belongs to the set"),
 ("Σ, Π", "abbreviations; both limits are inclusive — count the terms first"),
 ("n!", "∏ⱼ₌₁ⁿ j, and 0! = 1"),
 ("C(n,k)", "n!/((n−k)!k!) — the ordered count, divided by the k! orders you ignore"),
 ("(a+b)ⁿ", "= Σⱼ C(n,j) aʲ bⁿ⁻ʲ — the same coefficient, counting which brackets gave a"),
]

_terms = [
 ("set", "an amount of elements, finite or infinite"),
 ("element / member", "a thing that is in a set; x ∈ M"),
 ("subset ⊂", "every element of the first set is also in the second"),
 ("empty set ∅", "the set with no elements; a subset of every set"),
 ("cardinality # A", "the number of elements of A; also written |A|"),
 ("countable", "infinite, but the elements can be listed so each is reached: ℕ, ℤ, ℚ"),
 ("uncountable", "infinite and no such list exists: ℝ"),
 ("intersection ∩", "the elements in both sets"),
 ("union ∪", "the elements in at least one — the inclusive or"),
 ("disjoint", "A ∩ B = ∅; the two sets share nothing"),
 ("relative complement \\", "M \\ A — in M but not in A"),
 ("absolute complement ᶜ", "Aᶜ = {x | x ∉ A} — everything outside A"),
 ("Cartesian product ×", "the set of ordered pairs (a, b), one entry from each set"),
 ("ordered", "(a, b) ≠ (b, a); the opposite of how a set behaves"),
 ("De Morgan rules", "(A∪B)ᶜ = Aᶜ∩Bᶜ and (A∩B)ᶜ = Aᶜ∪Bᶜ"),
 ("∀ ∃ ∃!", "for all, there exists (at least one), there exists exactly one"),
 ("∧ ∨ ¬", "logical and, or, not"),
 ("⇒ ⇐ ⇔", "implies, is implied by, is equivalent to"),
 ("order relation", "for any two elements you can say which is smaller"),
 ("interval", "a set of reals; the bracket says whether the endpoint belongs"),
 ("Σ, Π", "sum and product over an index, both limits inclusive"),
 ("factorial n!", "the product 1·2·…·n; 0! = 1 by convention"),
 ("binomial coefficient", "C(n,k) — the number of unordered choices of k from n"),
]

def _table(rows, pad):
    return ("<table style='border-collapse:collapse;margin:12px auto 0'>%s</table>" % "".join(
        "<tr><td style='padding:%s 16px %s 0;vertical-align:top;white-space:nowrap'><b>%s</b></td>"
        "<td style='padding:%s 0'>%s</td></tr>" % (pad, pad, a, pad, b) for a, b in rows))
build_chapter(None, "Conclusion", icon="📋", chapter_open=False, anchor="conclusion",
  info=note_box("Everything on one screen:" + _table(_rules, "5px")
                + "<div style='margin-top:12px'>All content follows section 1.1 of the lecture "
                  "script" + cite(1) + ".</div>"),
  body=[note_box("<b>Glossary</b>" + _table(_terms, "4px")),
        note_box(
    "<b>ℕ with or without 0 is a convention, not a fact.</b> This script uses "
    "ℕ = {1, 2, 3, …} and writes ℕ₀ when zero is wanted" + cite(1) + "; a great many other "
    "texts, and essentially all of computer science, start at 0. Neither is wrong. When a "
    "formula involving ℕ is quoted, the convention has to be quoted with it.<br><br>"
    "<b>A set has no order and no repeats</b> — which means a Python <code>list</code> is not "
    "a set. <code>[2, 2, 5]</code> has three entries and a first element; <code>{2, 5}</code> "
    "has two and neither. Most of the counting mistakes in the exercises above come from "
    "treating one as the other, and that is exactly the distinction chapters 3 and 7 turn on: "
    "a Cartesian product is ordered, a choice is not.<br><br>"
    "<b>This notebook stops short of the subtleties.</b> Naive set theory, which is what is "
    "used here and throughout the course, runs into trouble with sets that contain themselves; "
    "avoiding that takes an axiom system nobody needs for biophysics" + cite(2) + ". "
    "Similarly, 'uncountable' is stated here and not proved — the diagonal argument belongs to "
    "a mathematics course.", grey=True),
        warn_box(
    "<b>The locks in this notebook set your pace; they are not an assessment.</b> The checks travel with "
    "the notebook, and the <b>Skip</b> button is there on purpose. Treat the skipped exercises as a note to "
    "yourself about what to revisit."),
        warn_box(
    "<b>Your numbers are not your neighbour's.</b> The exercise values are drawn from your seed. "
    "This makes copying pointless. It also means that your numbers differ from those on your "
    "neighbour's screen, so quote the seed when you ask someone about a result" + cite(5) + ".")])
