"""Notebooks v1.92 (22.12.2026, Werkstatt N) — ALLE MUSTERLÖSUNGEN BESTEHEN DIE STRENGE PRÜFUNG AUCH IM JUPYTER-LAB.
    python3 tests/regress/nb_lab_muster_r1.py --nb <Lab-Fassung.ipynb> [--nb …]
Jede Lab-Fassung (DIGICHEM_LAB=1 DIGICHEM_DIST=0) wird wie in test_answers ausgepackt und ausgeführt; dann geht der Test durch
alle Rechenaufgaben mit answer= (_NBRW, „calc“) und prüft wie der Knopf „Check“: erst check() der Aufgabe, dann die strenge Regel.
  A1  der volle Wert zählt
  A2  die Lösungszeile („💡 Solution“, _loesung_wert) zählt
  A3  auf zwei Nachkommastellen gerundet zählt, wo die Aufgabe ±0,005 oder mehr erlaubt
  A4  Rechenaufgaben ohne answer= (nur check(), keine strenge Regel, nicht im Leser) werden gezählt und genannt (kein Fehler)
exit 0 = NB LAB MUSTER R1 OK."""
import sys, os, re, json, io, contextlib
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
NBS = [os.path.abspath(A[i + 1]) for i, x in enumerate(A) if x == "--nb"]
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def main():
    import matplotlib; matplotlib.use("Agg")
    import IPython.display as ipd; ipd.display = lambda *a, **k: None
    sys.path.insert(0, os.path.dirname(HERE)); import megasrc
    schlecht, n, ohne, n_pr = {"A1": [], "A2": [], "A3": []}, 0, [], 0
    for NB in NBS:
        name = os.path.basename(NB).split("_v")[0]
        nb = json.load(open(NB, encoding="utf-8"))
        zelle = "".join(max(nb["cells"], key=lambda c: len("".join(c["source"])))["source"])
        src = "\n".join(l for l in megasrc.expand(zelle).splitlines() if not l.strip().startswith("%pip"))
        G = {"__name__": "__main__", "display": lambda *a, **k: None}
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(src, "m", "exec"), G)
        ok_streng = G.get("_streng_ok"); lw = G["_loesung_wert"]; tol0 = G["tol"]()
        ohne += ["%s %s" % (name, t) for t in G.get("_NBRW_OHNE", [])]
        for e in G["_NBRW"].values():
            if e.get("kind") != "calc": continue
            n += 1; a = e["answer"]() if callable(e["answer"]) else e["answer"]
            spec = {k: (tuple(v) if isinstance(v, (tuple, list)) else (v,)) for k, v in a.items()}
            def pruef(werte):
                vals = {k: float(str(s).replace(",", ".")) for k, s in werte.items()}
                ok, tip = e["check"](vals)
                if ok and ok_streng:
                    ok = all(ok_streng(a[k], vals[k], werte[k]) for k in werte if k in a)
                return bool(ok), tip
            fall = {"A1": {k: repr(float(s[0])) for k, s in spec.items()},
                    "A2": {k: lw(a[k]) for k in spec}}
            if all((s[1] if len(s) > 1 and s[1] is not None else tol0) >= 0.005 - 1e-12 for s in spec.values()):
                fall["A3"] = {k: "%.2f" % float(s[0]) for k, s in spec.items()}
            for nm, werte in fall.items():
                n_pr += 1
                try:
                    ok, tip = pruef(werte)
                except Exception as ex:
                    ok, tip = False, repr(ex)
                if not ok:
                    schlecht[nm].append("%s %s: %s → %s" % (name, e.get("task"), werte, re.sub("<[^>]+>", "", str(tip))[:80]))
    for nm in ("A1", "A2", "A3"):
        for s in schlecht[nm]: print("     · " + s)
        row(nm, n > 0 and not schlecht[nm], "%d Rechenaufgaben mit answer= in %d Notebooks, %d passen nicht" % (n, len(NBS), len(schlecht[nm])))
    row("A4", True, "%d Rechenaufgaben ohne answer= (nur check()): %s" % (len(ohne), ", ".join(ohne) or "keine"))
    print("%d Prüfungen" % n_pr)
    print("NB LAB MUSTER R1 OK" if not fails else "NB LAB MUSTER R1 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
