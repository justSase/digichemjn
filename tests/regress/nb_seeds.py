"""Every draw of the personal numbers gives exercises that can be solved (track T, 27.12.2026).

Successor of tests/alt/test_seed_sweep.py (only Complex, over the retired drawer) for ALL notebooks with personal
numbers. Each seed is a whole new run of the notebook's code cell, as a student gets it from the downloaded .ipynb.

    python3 tests/regress/nb_seeds.py --nb <Lab build .ipynb or its notebooks/ folder> [--seeds 25]
  S1  the run itself works for every seed (a hint that gives its answer away raises there: _hint_check)
  S2  every computing task with answer=: all values are finite and the right answer passes check() and the strict rule
  S3  the answer of the solution line (_loesung_wert) passes too
  S4  every single field with a clearly wrong value (sign and size changed) is refused
  S5  every coding task: the sample solution passes its check
  S6  the seeds really draw different numbers in the notebooks that have personal numbers (else nothing was tested)
exit 0 = NB SEEDS OK."""
import contextlib
import glob
import io
import json
import math
import os
import random
import re
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import IPython.display as ipd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

warnings.simplefilter("ignore")
ipd.display = lambda *a, **k: None
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import megasrc  # noqa: E402

A = sys.argv[1:]
SRC = os.path.abspath(A[A.index("--nb") + 1])
N = int(A[A.index("--seeds") + 1]) if "--seeds" in A else 25
# notebooks whose exercises have few values on purpose: {name: all combinations}. Introduction: 5 concentrations x 5
# absorbances (notebooks/start-here/chapters/_setup.py, TV), so 100 seeds can never give more than 25 draws.
POOL = {"Start_Here": 25}
FILES = sorted(glob.glob(os.path.join(SRC, "*", "*_v*.ipynb"))) if os.path.isdir(SRC) else [SRC]
bad = {k: [] for k in ("S1", "S2", "S3", "S4", "S5")}
fails, same, runs, checks, codes = [], [], 0, 0, 0


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", detail), flush=True)
    if not ok:
        fails.append(name)


def text(x):
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", str(x)))[:90]


for path in FILES:
    name = os.path.basename(path).split("_v")[0]
    with open(path, encoding="utf-8") as fh:
        cell = "".join(max(json.load(fh)["cells"], key=lambda c: len("".join(c["source"])))["source"])
    code = compile("\n".join(x for x in megasrc.expand(cell).splitlines() if not x.strip().startswith("%pip")), "nb", "exec")
    seen = set()
    for k in range(N):
        random.seed(1000 + k)
        G = {"__name__": "__main__", "display": lambda *a, **k: None}
        runs += 1
        tag = "%s seed %d" % (name, k)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exec(code, G)
        except Exception as ex:
            bad["S1"].append("%s: %s" % (tag, text(repr(ex))))
            continue
        draw = []
        for e in list(G["_NBRW"].values()):
            if e.get("kind") == "calc":
                ans = e["answer"]() if callable(e["answer"]) else e["answer"]
                spec = {f: (tuple(v) if isinstance(v, (tuple, list)) else (v,)) for f, v in ans.items()}
                draw.append((e.get("task"), tuple(round(float(s[0]), 9) for s in spec.values())))

                def ask(values, e=e, ans=ans):
                    vals = {f: float(str(s).replace(",", ".").replace("−", "-")) for f, s in values.items()}
                    ok, tip = e["check"](vals)
                    if ok and G.get("_streng_ok"):
                        ok = all(G["_streng_ok"](ans[f], vals[f], values[f]) for f in values if f in ans)
                    return bool(ok), tip
                right = {f: repr(float(s[0])) for f, s in spec.items()}
                where = "%s %s %s" % (tag, e.get("task"), right)
                if not all(math.isfinite(float(s[0])) for s in spec.values()):
                    bad["S2"].append(where + ": not finite")
                    continue
                checks += 1
                try:
                    ok, tip = ask(right)
                    if not ok:
                        bad["S2"].append("%s → %s" % (where, text(tip)))
                    ok, tip = ask({f: str(G["_loesung_wert"](ans[f])) for f in spec})
                    if not ok:
                        bad["S3"].append("%s → %s" % (where, text(tip)))
                    for f, s in spec.items():
                        period = float(s[2]) if len(s) > 2 and s[2] else 0
                        v = float(s[0])
                        wrong = v + period * 0.37 if period else -v * 3 - 7
                        if ask(dict(right, **{f: repr(wrong)}))[0]:
                            bad["S4"].append("%s: %s = %r accepted" % (where, f, wrong))
                except Exception as ex:
                    bad["S2"].append("%s: %s" % (where, text(repr(ex))))
        for key, fn in list(G.get("_PRUEFE", {}).items()):
            sol = next((e.get("solution") for e in G["_NBRW"].values() if e.get("kind") == "code" and e.get("task") == key), None)
            sol = sol() if callable(sol) else sol
            chk = fn if callable(fn) else (fn.get("check") if isinstance(fn, dict) else fn[0])
            if not sol:
                continue
            codes += 1
            ns = dict(G, __name__="x")      # as in the notebook: helpers such as softmax are there
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    exec("import numpy as np\n" + str(sol), ns)
                    ok, tip = chk(ns)
            except Exception as ex:
                ok, tip = False, repr(ex)
            if not ok:
                bad["S5"].append("%s %s: %s" % (tag, key, text(tip)))
        seen.add(tuple(draw))
        plt.close("all")
    print("     %-40s %d seeds, %d different draws" % (name, N, len(seen)), flush=True)
    pool = next((n for stem, n in POOL.items() if name.startswith(stem)), None)
    if pool:                                                      # small on purpose: most combinations must turn up
        few = len(seen) < min(max(2, N // 3), pool * 3 // 4)
    else:                                                         # a notebook without computing tasks draws nothing here
        few = any(d for d in seen) and len(seen) < max(2, N // 3)
    if few:
        same.append("%s (%d)" % (name, len(seen)))
for k, what in (("S1", "%d runs, broken" % runs), ("S2", "%d answers, right one refused" % checks), ("S3", "solution line refused"),
                ("S4", "wrong value accepted"), ("S5", "%d coding tasks, sample solution refused" % codes)):
    for x in bad[k][:6]:
        print("     · " + x)
    row(k, not bad[k] and (k != "S5" or codes), "%s: %d" % (what, len(bad[k])))
row("S6", not same, "few different draws: %s" % (same or "none"))
print("NB SEEDS OK" if not fails else "NB SEEDS RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
