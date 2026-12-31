import sys as _sys, nbpick as _nbpick; _nbpick.argv_fix(_sys.argv)   # E28: ohne Angabe die Vorlage
NBFILE=1
"""Runde 7 (10.12.2026, Werkstatt N; Sase: „Lösung zeigen erst nach dem letzten Hinweis“) — DIE LÖSUNG HINTER DEN HINWEISEN IM
JUPYTER/LAB-DOKUMENT. Das Notebook läuft in reinem Python (wie test_gating); geprüft wird die Lösungszeile (_SOLGATE[...]["rows"]).
  L1 Aufgabe mit Hinweisen und `answer`: der Knopf „💡  Solution“ ist NICHT in der Zeile, dort steht „Look at the hints first.“
  L2 nach dem letzten Hinweis ist der Knopf da; ein Klick zeigt die Lösung (Werte aus `answer`) und zählt als ⤳ (skip)
  L3 Neuladen: ein neuer Lauf (frisch, gleiche Heimat) holt den Stand der Hinweise und zeigt den Knopf gleich (localStorage/Datei
     wie der Fortschritt; hier die Datei ~/.digichemjn/<id>.hints)
  L4 gelöst → der Knopf ist da, auch ohne Hinweise
  L5 ohne Hinweise ist der Knopf gleich da (wie bisher)"""
import json, io, contextlib, os, sys, tempfile
import matplotlib; matplotlib.use("Agg")
import IPython.display as ipd; ipd.display = lambda *a, **k: None
NB = sys.argv[1] if len(sys.argv) > 1 else "Vorlage_v1.89.ipynb"
src = "\n".join(l for l in __import__("megasrc").expand("".join(max(json.load(open(NB))["cells"], key=lambda c: len("".join(c["source"])))["source"])).splitlines() if not l.strip().startswith("%pip"))
HEIM = tempfile.mkdtemp(prefix="loesung-"); os.environ["HOME"] = HEIM
def lauf():
    G = {"__name__": "__main__", "display": lambda *a, **k: None}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "m", "exec"), G)
    G["_persist_ok"] = lambda: True             # wie in einem echten Kernel: der Stand wird gemerkt
    if "_HINTS_READ" in G:                       # reines Python kennt keinen echten Kernel: den gemerkten Stand jetzt lesen
        G["_HINTS_READ"]["done"] = False
        for _k in list(G["_SOLGATE"]): G["_sol_tor"](_k)
    return G
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det))
    if not ok: fails.append(n)
G = lauf()
if "_SOLGATE" not in G:
    for n in ("L1", "L2", "L3", "L4", "L5"): row(n, False, "keine Lösungszeile (_SOLGATE fehlt)")
    print("FAILURES: " + ", ".join(fails)); sys.exit(1)
def zeile(G, k):
    r = (G["_SOLGATE"].get(k) or {}).get("rows") or []
    if not r: return None
    kids = list(r[0].children); inner = kids[0].children[0] if kids and getattr(kids[0], "children", None) else None
    btn = inner if inner is not None and "nbsol-zeigen" in getattr(inner, "_dom_classes", ()) else None
    satz = getattr(inner, "value", "") if btn is None and inner is not None else ""
    return {"knopf": btn, "satz": "hints first" in satz, "need": G["_SOLGATE"][k]["need"]}
ks = [k for k, g in G["_SOLGATE"].items() if g.get("need") and g.get("rows")]
k = ks[0] if ks else None
z0 = zeile(G, k) if k else None
row("L1", bool(z0) and z0["knopf"] is None and z0["satz"], (k, z0))
hb = G["_HINT_WIDGETS"][k][0]
for _ in range(z0["need"] if z0 else 0): hb.click()
z1 = zeile(G, k); out = None
if z1 and z1["knopf"] is not None:
    z1["knopf"].click(); out = G["_SOLGATE"][k]["rows"][0]
    sol = [c for c in G["_SOLGATE"][k]["rows"][0].children]
st = G["_TASKS"]["state"].get(k)
row("L2", bool(z1) and z1["knopf"] is not None and st == "skip", (z1 and bool(z1["knopf"]), st))
G2 = lauf(); z2 = zeile(G2, k)
# T (29.12.2026): a notebook without tracked progress (template, introduction) keeps nothing, so the hints start afresh
_kept = G2["META"].get("fortschritt") is not False
row("L3", bool(z2) and (z2["knopf"] is not None) == _kept,  ("Datei", os.listdir(os.path.join(HEIM, ".digichemjn")) if os.path.isdir(os.path.join(HEIM, ".digichemjn")) else None))
k2 = ks[1] if len(ks) > 1 else None
if k2 is None:      # one written exercise only (ML): L4 on a fresh state of the same one
    __import__("shutil").rmtree(os.path.join(HEIM, ".digichemjn"), ignore_errors=True); G2, k2 = lauf(), k
z3a = zeile(G2, k2); G2["task_solved"](k2); z3 = zeile(G2, k2)
row("L4", bool(z3a) and z3a["knopf"] is None and z3["knopf"] is not None, (k2, bool(z3a and z3a["knopf"]), bool(z3["knopf"])))
w = G2["_loesung_zeile"]("ohne-hinweise", lambda: "x = 1"); z5 = zeile(G2, "ohne-hinweise")
row("L5", bool(z5) and z5["knopf"] is not None, bool(z5 and z5["knopf"]))
print("FAILURES: " + ", ".join(fails) if fails else "LAB LÖSUNG OK"); sys.exit(1 if fails else 0)
