"""Run every standalone regression script once and record the result.

Purpose: one command for the safety net of the toolkit refactor (track T). Each
script in tests/regress/ that has a command line (not a run.py module) and each
tests/test_*.py runs in its own process with a timeout; the table records exit
code, duration and the last line of output.

    python3 tests/run_regress.py [--root DIR] [--lab FILE.ipynb] [--only a,b] [--skip a,b] [--json out.json]
                                 [--compare base.json] [--timeout 900]

--root     the digichemjn tree to test (default: this one); its dist/ and built
           .ipynb files must exist (build first).
--lab      a Lab build of the introduction (DIGICHEM_LAB=1 DIGICHEM_DIST=0, kept apart from the
           tree, because it has the same file name) for the nb_lab_* scripts and kein_skin/kein_schalter.
--compare  exit 1 if any script that was green in base.json is not green now (red or not run).
           Without --compare too: exit 1 if any script is red. Not run is printed, not counted as red.

Each script ends as green (exit 0), red, or NOT RUN with a reason (track T package 4, 27.12.2026): a script whose
requirement is missing here (REQUIRES below: the Lab build, dist/, a Pyodide with packages, code-server, other
Pythons, the shared checks in werkstatt/werkzeug) does not run and never counts as green. Environment:
DIGICHEM_PYODIDE_DIR (with numpy*.whl), DIGICHEM_CODE_SERVER, DIGICHEM_COLD=1 (pip may install jupyterlab),
DIGICHEM_PYTHONS=1 (the --py38/--py39/--py310/--w7 runs), DIGICHEM_WERKZEUG (folder with umbrueche.js).

Scripts that need a local Pyodide (cdn.jsdelivr.net is blocked in the
container) report so themselves; the comparison is always against a baseline
recorded in the same container.
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

# run.py modules (TESTS = [...]) need the JupyterLab matrix runner in tests/alt/;
# they are not standalone and are listed here so the table says so.
MODULES = {"dir_e23_12", "dir_e23_14", "dir_e23_15", "js_e23_10", "js_e23_11",
           "js_e23_18", "hw_e21", "js_e22"}

# scripts that need a notebook file argument: the template build is the default
NEEDS_IPYNB = {"cold", "js_e40_j2", "py_e25_c", "py_e25_v"}   # 27.12.: the others went to tests/alt/regress
# scripts that need a Lab build of the notebook (DIGICHEM_LAB=1 build)
NEEDS_LAB = {"nb_seeds", "nb_lab_genau", "nb_lab_muster_r1", "nb_lab_streng_r1", "wrong_answers"}
# what a script needs beyond this tree (track T package 4); "dist" is found in the script itself
REQUIRES = {
    "nb_seeds": "lab",
    "test_answers": "lab", "test_fixed": "lab", "test_gating": "lab", "test_loesung": "lab", "test_merge": "lab",
    "test_modes": "lab", "test_portable": "lab",
    "leser_aufgaben": "pyodide", "reader_run_live": "pyodide", "js_e40_j2": "pyodide",
    "py_e38a_p3": "code-server", "cold": "pip", "py_e25_v": "pythons", "runde6": "werkzeug",
}
REASON = {
    "lab": "needs the Lab build (DIGICHEM_LAB=1 DIGICHEM_DIST=0): runs in the Lab suite",
    "dist": "needs dist/ (a normal build)",
    "pyodide": "needs a local Pyodide with packages (DIGICHEM_PYODIDE_DIR with numpy*.whl)",
    "code-server": "needs code-server (DIGICHEM_CODE_SERVER)",
    "pip": "needs pip access to jupyterlab (DIGICHEM_COLD=1)",
    "pythons": "needs Python 3.8/3.9/3.10 and Windows 7 (DIGICHEM_PYTHONS=1)",
    "werkzeug": "needs werkstatt/werkzeug (umbrueche.js; DIGICHEM_WERKZEUG)",
}


def werkzeug(root: str) -> str | None:
    for c in (os.environ.get("DIGICHEM_WERKZEUG") or "", os.path.join(root, "..", "..", "claude", "werkzeug"),
              os.path.join(root, "..", "..", "werkzeug")):
        if c and os.path.isfile(os.path.join(c, "umbrueche.js")):
            return os.path.abspath(c)
    return None


def missing(root: str, name: str, path: str) -> str | None:
    """The reason why the script cannot run here, or None."""
    need = REQUIRES.get(name)
    if need is None:
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        need = "dist" if re.search(r"""--dist|["']dist["']\)""", src) else None
    has_dist = os.path.isdir(os.path.join(root, "dist"))
    ok = {"lab": not has_dist, "dist": has_dist,
          "pyodide": bool(glob.glob(os.path.join(os.environ.get("DIGICHEM_PYODIDE_DIR") or "/-", "numpy*.whl"))),
          "code-server": bool(os.environ.get("DIGICHEM_CODE_SERVER")), "pip": os.environ.get("DIGICHEM_COLD") == "1",
          "pythons": os.environ.get("DIGICHEM_PYTHONS") == "1", "werkzeug": werkzeug(root) is not None}
    if name in ("runde6", "leser_aufgaben", "reader_run_live") and not has_dist:      # need both
        return REASON["dist"]
    return None if need is None or ok[need] else REASON[need]


def newest(root: str, folder: str, pattern: str) -> str | None:
    hits = sorted(glob.glob(os.path.join(root, folder, pattern)))
    return hits[-1] if hits else None


def commands(root: str, lab: str | None = None) -> list[tuple[str, list[str]]]:
    py = sys.executable
    vorlage = (newest(root, os.path.join("notebooks", "vorlage"), "Vorlage_v*.ipynb")
               or newest(root, "vorlage", "Vorlage_v*.ipynb") or "MISSING-vorlage.ipynb")
    out = []
    for path in sorted(glob.glob(os.path.join(root, "tests", "regress", "*.py"))):
        name = os.path.basename(path)[:-3]
        if name.startswith("_") or name in MODULES:
            continue
        args = [py, path]
        if name in NEEDS_IPYNB:
            # js_e40_j2 looks at kept results; the template keeps none since 1.94 (n2, 27.12.2026)
            args.append(newest(root, os.path.join("notebooks", "sets"), "*_v*.ipynb") or vorlage if name == "js_e40_j2" else vorlage)
        if name in NEEDS_LAB:
            args += ["--nb", lab or vorlage]
        if name == "nb_seeds":      # every notebook of the Lab build, not only the template
            args[-1] = os.path.dirname(os.path.dirname(lab or vorlage))
        if name in ("kein_skin", "kein_schalter") and lab:
            args += ["--lab", os.path.dirname(lab)]
        if name == "runde6" and werkzeug(root):
            args += ["--werkzeug", werkzeug(root)]
        out.append(("regress/" + name, args, missing(root, name, path)))
    for path in sorted(glob.glob(os.path.join(root, "tests", "test_*.py"))):
        name = os.path.basename(path)[:-3]
        # test_loesung looks at kept hints; the template keeps nothing since 1.94 (n2, 27.12.2026)
        nb = (newest(root, os.path.join("notebooks", "sets"), "*_v*.ipynb") or vorlage) if name == "test_loesung" else vorlage
        out.append((name, [py, path, nb], missing(root, name, path)))
    return out


def last_line(text: str) -> str:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    return lines[-1][:200] if lines else ""


def run(root: str, only: set[str], skip: set[str], timeout: int, lab: str | None = None) -> dict[str, dict]:
    res: dict[str, dict] = {}
    env = dict(os.environ)
    env.setdefault("TMPDIR", os.path.join(os.path.dirname(root), "tmp"))
    for name, args, why in commands(root, lab):
        short = name.split("/")[-1]
        if (only and short not in only) or short in skip:
            continue
        if why:
            res[name] = {"exit": None, "status": "not run", "reason": why, "seconds": 0, "last": "",
                         "ok_rows": 0, "red_rows": 0}
            print(f"{name:<28} NOT RUN  {why}")
            continue
        t0 = time.time()
        try:
            p = subprocess.run(args, cwd=root, env=env, capture_output=True, text=True, timeout=timeout)
            code, text = p.returncode, p.stdout + "\n" + p.stderr
        except subprocess.TimeoutExpired as exc:
            code = "timeout"
            out = exc.stdout or ""
            text = out.decode("utf-8", "replace") if isinstance(out, bytes) else out
        dt = time.time() - t0
        reds = sum(1 for ln in text.splitlines() if " RED " in ln or ln.startswith("RED") or "  RED" in ln)
        oks = sum(1 for ln in text.splitlines() if " ok " in ln or ln.lstrip().startswith("ok "))
        status, reason = ("green" if code == 0 else "red"), None
        bad = [ln.strip() for ln in text.splitlines()
               if re.search(r"\b(RED|BAD)\b", ln) and not ln.startswith("FAILURES")]
        if code != 0 and bad and all("NOT RUN" in ln for ln in bad):     # only rows that could not run here
            status, reason = "not run", bad[0][:160]
        res[name] = {"exit": code, "status": status, "reason": reason, "seconds": round(dt, 1),
                     "last": last_line(text), "ok_rows": oks, "red_rows": reds}
        print(f"{name:<28} {status:<8} exit={code!s:<7} {dt:6.1f}s  ok={oks:<4d} red={reds:<4d} "
              f"{(reason or res[name]['last'])[:90]}")
        sys.stdout.flush()
    return res


def main(argv: list[str]) -> int:
    def opt(flag: str, default: str | None = None) -> str | None:
        return argv[argv.index(flag) + 1] if flag in argv else default

    root = os.path.abspath(opt("--root", os.path.dirname(HERE)))
    only = set(filter(None, (opt("--only", "") or "").split(",")))
    skip = set(filter(None, (opt("--skip", "") or "").split(",")))
    lab = opt("--lab")
    res = run(root, only, skip, int(opt("--timeout", "900")), os.path.abspath(lab) if lab else None)
    count = {k: sum(1 for r in res.values() if r["status"] == k) for k in ("green", "red", "not run")}
    print(f"\n{len(res)} scripts: {count['green']} green, {count['red']} red, {count['not run']} not run")
    if opt("--json"):
        with open(opt("--json"), "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)
    base = opt("--compare")
    if base:
        with open(base, encoding="utf-8") as fh:
            old = json.load(fh)
        lost = [n for n, r in old.items() if r["exit"] == 0 and n in res and res[n]["status"] != "green"]
        before = sum(1 for r in old.values() if r["exit"] == 0)
        print(f"compare with {base}: {before} green before, {len(lost)} lost")
        for n in lost:
            print("  LOST", n, res[n]["status"], (res[n].get("reason") or res[n]["last"])[:120])
        if lost:
            return 1
    return 1 if count["red"] else 0      # the worst script counts; "not run" is only printed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
