"""Notebooks v1.90 (21.12.2026, Werkstatt N) — die Wahl der Genauigkeit fällt auch im Jupyter-Lab weg (VORMERKEN, Sase 21.12.).
    python3 tests/regress/nb_lab_genau.py --nb <Lab-Fassung.ipynb>
Die Lab-Fassung der Einführung (DIGICHEM_LAB=1 DIGICHEM_DIST=0 python3 toolkit/build/notebook.py start-here) wird wie in test_answers
ausgepackt und ausgeführt; danach fragt der Test den Stand ab.
  L1  set_difficulty("strict") und ("gentle") ändern nichts: die Stufe bleibt „standard“, tol() bleibt 5e-3
  L2  das Lab hat keine Auswahl „Difficulty“ mehr (kein _diff-Widget, das Zahnrad heißt „Content“/„Inhalt“)
  L3  ein Fortschrittscode mit Genauigkeit „t“ (streng) oder „g“ wird angenommen, die Aufgaben zählen danach als „standard“
exit 0 = NB LAB GENAU OK."""
import sys, os, glob, json, base64
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
if "--nb" in A:
    NB = os.path.abspath(A[A.index("--nb") + 1])
else:
    k = sorted(glob.glob(os.path.join(ROOT, "notebooks", "start-here", "Start_Here_*_v*.ipynb")))
    NB = k[-1] if k else ""
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def main():
    if not os.path.isfile(NB):
        row("L0", False, "keine Notebook-Datei: %r" % NB); print("NB LAB GENAU RED: L0"); return 1
    import io, json as _json, contextlib
    import matplotlib; matplotlib.use("Agg")
    import IPython.display as ipd; ipd.display = lambda *a, **k: None
    sys.path.insert(0, os.path.dirname(HERE)); import megasrc       # wie test_answers: die große Zelle ausgepackt
    nb = _json.load(open(NB, encoding="utf-8"))
    zelle = "".join(max(nb["cells"], key=lambda c: len("".join(c["source"])))["source"])
    src = "\n".join(l for l in megasrc.expand(zelle).splitlines() if not l.strip().startswith("%pip"))
    G = {"__name__": "__main__", "display": lambda *a, **k: None}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, "m", "exec"), G)
    r = {"strict": G["set_difficulty"]("strict"), "tol_s": G["tol"]()}
    r["gentle"] = G["set_difficulty"]("gentle"); r["tol_g"] = G["tol"]()
    G["set_difficulty"]("standard")
    row("L1", r["strict"] == "standard" and r["gentle"] == "standard" and abs(r["tol_s"] - 5e-3) < 1e-12 and abs(r["tol_g"] - 5e-3) < 1e-12,
        "set_difficulty('strict') → %s (tol %g) · ('gentle') → %s (tol %g)" % (r["strict"], r["tol_s"], r["gentle"], r["tol_g"]))
    alt = [x for x in ('Dropdown(options=[("Gentle', "Difficulty \\u00b7 Content", "Difficulty · Content", "Schwierigkeit · Inhalt",
                       "title=\"difficulty") if x in src]
    row("L2", "_diff" not in G and not alt, "_diff-Widget: %s · alte Stellen im Notebook: %s" % ("_diff" in G, alt))
    T = G["_TASKS"]; o = T["order"]
    for k in o[:2]:
        T["state"][k] = "done"
    c = G["progress_code"]()
    teile = base64.urlsafe_b64decode(c + "=" * (-len(c) % 4)).decode().rsplit("|", 1)[0].split("|")
    erg = []
    for d in ("t" * len(o), "g" * len(o)):
        body = "|".join(teile[:3] + [d])
        code = base64.urlsafe_b64encode((body + "|" + G["_code_tag"](body)).encode()).decode().rstrip("=")
        with contextlib.redirect_stdout(io.StringIO()):
            ok, msg = G["apply_progress_code"](code)
        erg.append((bool(ok), sorted(set(T["diff"].values()))))
    row("L3", len(teile) == 4 and all(e[0] and e[1] in ([], ["standard"]) for e in erg),
        "Codes mit „t…“ / „g…“: angenommen %s · Stufen danach %s" % ([e[0] for e in erg], [e[1] for e in erg]))
    print("NB LAB GENAU OK" if not fails else "NB LAB GENAU RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
