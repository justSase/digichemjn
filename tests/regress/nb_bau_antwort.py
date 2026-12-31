"""Notebooks v1.90 (21.12.2026, Werkstatt N) — der Bau bricht ab, wenn einer Rechenaufgabe answer= fehlt (sonst fehlt sie still im Leser).
    python3 tests/regress/nb_bau_antwort.py
  B1  toolkit/paket.py antworten_pruefen(): nichts fehlt → ok; steht die Aufgabe in NUR_WARNUNG (hier nur zum Test gefüllt) → WARNUNG mit der Liste;
      eine Aufgabe mehr → Abbruch; NUR_WARNUNG ist leer (27.12.2026: auch die Modellierung hat alle Antworten); jedes andere Notebook mit einer fehlenden Aufgabe → Abbruch mit Meldung
  B2  echter Bau: die Vorlage, in der bei einer Rechenaufgabe (k01, t1) answer= fehlt, bricht mit „BAU ABGEBROCHEN … t1“ ab;
      die unveränderte Vorlage baut
exit 0 = NB BAU ANTWORT OK."""
import sys, os, re, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def main():
    sys.path.insert(0, os.path.join(ROOT, "toolkit"))
    import paket
    f = getattr(paket, "antworten_pruefen", None)
    if f is None:
        row("B1", False, "toolkit/paket.py hat keine antworten_pruefen()")
    else:
        log, leer = [], not paket.NUR_WARNUNG
        paket.NUR_WARNUNG = {"intro-modeling": ("t1", "t2", "t3", "t4", "t6", "t8")}
        def ruf(nb, ohne):
            try:
                return f(nb, ohne, log.append)
            except SystemExit as e:
                return "abbruch: " + str(e)
        a = ruf("sets", [])
        b = ruf("intro-modeling", ["t1", "t2", "t3", "t4", "t6", "t8"])
        c = ruf("intro-modeling", ["t1", "t5"])
        d = ruf("sets", ["t3"])
        ok = leer and a == "ok" and b == "warnung" and any("t1, t2, t3, t4, t6, t8" in x for x in log) and c.startswith("abbruch") and "t5" in c \
             and d.startswith("abbruch") and "t3" in d and "answer=" in d
        row("B1", ok, "leer → %s · Modellierung 6 → %s · Modellierung +t5 → %s · Mengen t3 → %s" % (a, b, c[:60], d[:60]))
    # B2: echter Bau der Vorlage, einmal mit fehlendem answer=
    tmp = tempfile.mkdtemp(prefix="nb_bau_", dir=os.environ.get("TMPDIR"))
    try:
        erg = {}
        for name, kaputt in (("unverändert", False), ("ohne answer=", True)):
            w = os.path.join(tmp, name.replace(" ", "_").replace("=", ""))
            shutil.copytree(os.path.join(ROOT, "toolkit"), os.path.join(w, "toolkit"), ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(os.path.join(ROOT, "notebooks", "vorlage"), os.path.join(w, "notebooks", "vorlage"), ignore=shutil.ignore_patterns("*.ipynb", "__pycache__"))
            if kaputt:
                k = os.path.join(w, "notebooks", "vorlage", "chapters", "k01.py"); t = open(k, encoding="utf-8").read()
                n = len(re.findall(r",\s*answer=lambda: \{[^}]*\}(?=[,)])", t))
                t2 = re.sub(r",\s*answer=lambda: \{[^}]*\}(?=[,)])", "", t, count=1)      # wrong=… may follow
                open(k, "w", encoding="utf-8").write(t2)
                erg["geändert"] = n >= 1 and t2 != t
            p = subprocess.run([sys.executable, os.path.join(w, "toolkit", "build", "notebook.py"), "vorlage"], cwd=w, capture_output=True, text=True, timeout=900)
            aus = p.stdout + p.stderr
            m = re.search(r"BAU ABGEBROCHEN[^\n]*", aus)
            erg[name] = (p.returncode, m.group(0)[:140] if m else "")
        u, k = erg["unverändert"], erg["ohne answer="]
        row("B2", erg.get("geändert") and u[0] == 0 and not u[1] and k[0] != 0 and "t1" in k[1],
            "unverändert: rc %d %s · ohne answer= (k01 t1): rc %d „%s“" % (u[0], u[1] or "", k[0], k[1]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("NB BAU ANTWORT OK" if not fails else "NB BAU ANTWORT RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
