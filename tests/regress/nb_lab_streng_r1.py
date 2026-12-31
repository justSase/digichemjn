"""Notebooks v1.92 (22.12.2026, Werkstatt N) — DIE STRENGE PRÜFUNG AUCH IM JUPYTER-LAB (gleiche Regel wie im Leser).
    python3 tests/regress/nb_lab_streng_r1.py --nb <Lab-Fassung.ipynb>
Die Lab-Fassung der Einführung (DIGICHEM_LAB=1 DIGICHEM_DIST=0 python3 toolkit/build/notebook.py start-here) wird wie in test_answers
ausgepackt und ausgeführt; dann bekommt numeric_answer/choice_answer eine Probe-Aufgabe (Soll 42,857142857, Toleranz ±0,006,
eine nachsichtige check()-Funktion wie in vielen Kapiteln) und wird per Klick geprüft.
  L1  richtig gerundet zählt, sonst nicht: 42.86 · 42,857 · 42.8571 zählen; 42.87 · 42.858 · 42.9 · 43 nicht
      (vorher ließ check() 42.858 und 42.862 durch)
  L2  die Rückmeldung nennt keine Richtung: kein „too high/low“, „zu hoch/niedrig“, „close“, „knapp“
  L3  drei falsche Versuche → der vierte wird nicht geprüft, es kommt „Hinweis 1“; nach Hinweis 1 wird wieder geprüft;
      sind alle Hinweise offen, keine Sperre mehr (Zahlen und Auswahl)
exit 0 = NB LAB STRENG OK."""
import sys, os, re, glob, json
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
NB = os.path.abspath(A[A.index("--nb") + 1]) if "--nb" in A else ""
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def alle(w):
    yield w
    for c in getattr(w, "children", ()) or ():
        yield from alle(c)
def main():
    if not os.path.isfile(NB):
        row("L0", False, "keine Notebook-Datei: %r" % NB); print("NB LAB STRENG RED: L0"); return 1
    import io, contextlib
    import matplotlib; matplotlib.use("Agg")
    import IPython.display as ipd; ipd.display = lambda *a, **k: None
    sys.path.insert(0, os.path.join(ROOT, "tests")); sys.path.insert(0, os.path.dirname(HERE)); import megasrc
    nb = json.load(open(NB, encoding="utf-8"))
    zelle = "".join(max(nb["cells"], key=lambda c: len("".join(c["source"])))["source"])
    src = "\n".join(l for l in megasrc.expand(zelle).splitlines() if not l.strip().startswith("%pip"))
    G = {"__name__": "__main__", "display": lambda *a, **k: None}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, "m", "exec"), G)
    FB = []
    G["_feedback"] = lambda out, ok, tip, extra=None: FB.append((bool(ok), str(tip or "")))
    G["task_solved"] = lambda k: None; G["task_wrong"] = lambda k, route="answer": None
    SOLL, TOL = 42.857142857, 0.006
    def neu_zahl(task):
        box = G["numeric_answer"]([("pct", "Anteil in % =")], lambda v: (abs(v["pct"] - SOLL) <= TOL, "Divide the open ones by all, times 100."),
                                  task=task, answer={"pct": (SOLL, TOL)})
        ws = list(alle(box))
        inp = [w for w in ws if type(w).__name__ == "Text" and "nbnum" in getattr(w, "_dom_classes", ())][0]
        btn = [w for w in ws if type(w).__name__ == "Button" and "Check" in (w.description or "")][0]
        def pruef(s):
            inp.value = s; FB.clear(); btn.click(); return FB[-1] if FB else (None, "")
        return pruef
    # L1
    erg = {}
    for i, (s, soll) in enumerate([("42.86", True), ("42,857", True), ("42.8571", True), ("42.87", False), ("42.858", False),
                                   ("42.862", False), ("42.9", False), ("43", False)]):
        p = neu_zahl("probe_l1_%d" % i); r = p(s); erg[s] = (r[0], soll)
    row("L1", all(a == b for a, b in erg.values()), " · ".join("%s→%s" % (s, "zählt" if a else "nein") for s, (a, b) in erg.items()))
    # L2: Rückmeldungen knapp daneben und weit daneben
    p = neu_zahl("probe_l2"); t1 = p("42.87")[1]; t2 = p("97.5")[1]; t3 = p("42.858")[1]
    bad = re.findall(r"(?i)too (high|low|big|small|large)|zu (hoch|niedrig|groß|klein)|\bclose\b|knapp|nearly|almost", " ".join([t1, t2, t3]))
    row("L2", not bad, "Tipps: %r · %r · %r%s" % (t1[:50], t2[:50], t3[:50], (" · verrät %s" % bad) if bad else ""))
    # L3: Bremse mit zwei Hinweisen
    sg = G.get("_SOLGATE"); hs = G.get("_HINTS")
    task = "probe_l3"; sg[task] = {"need": 2, "fns": []}
    p = neu_zahl(task)
    for s in ("40", "41", "44"): p(s)
    v4 = p("42.86")
    hs[task] = 1; v5 = p("42.86")
    task2 = "probe_l3b"; sg[task2] = {"need": 2, "fns": []}; hs[task2] = 2; p2 = neu_zahl(task2)
    for s in ("1", "2", "3", "4", "5", "6", "7"): p2(s)
    v6 = p2("42.86")
    # Auswahl
    task3 = "probe_l3c"; sg[task3] = {"need": 1, "fns": []}
    box = G["choice_answer"]("Welche?", ["a", "b", "c", "d"], lambda i, l: (i == 1, ""), task=task3, answer=1)
    ws = list(alle(box)); rb = [w for w in ws if type(w).__name__ == "RadioButtons"][0]
    cb = [w for w in ws if type(w).__name__ == "Button" and "Check" in (w.description or "")][0]
    def wahl(i):
        rb.value = rb.options[i]; FB.clear(); cb.click(); return FB[-1] if FB else (None, "")
    for i in (0, 2, 3): wahl(i)
    c4 = wahl(1); hs[task3] = 1; c5 = wahl(1)
    ok3 = (v4[0] is False and re.search(r"(?i)hint 1|hinweis 1", v4[1]) and v5[0] is True and v6[0] is True
           and c4[0] is False and re.search(r"(?i)hint 1|hinweis 1", c4[1]) and c5[0] is True)
    row("L3", bool(ok3), "Zahl: 4. Versuch → %s %r · nach Hinweis 1 → %s · alle Hinweise offen, 7 falsche → %s · Auswahl: 4. → %s %r · danach → %s"
        % (v4[0], v4[1][:60], v5[0], v6[0], c4[0], c4[1][:40], c5[0]))
    print("NB LAB STRENG OK" if not fails else "NB LAB STRENG RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
