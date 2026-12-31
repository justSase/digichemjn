"""Snapshot of everything the notebook build writes: record once, compare after every change.

Purpose: safety net for the toolkit refactor (track T). The build is deterministic
(two clean builds of all six notebooks: 65 of 65 files byte-equal), so the
comparison is strict: raw md5 per file. A second, normalised md5 per file says
whether a difference is only packing (zlib/bz2/base85 of the same text, JSON key
order or whitespace) or real content.

    python3 tests/notebooks/build_snapshot.py record  [--root DIR] --out manifest.json
    python3 tests/notebooks/build_snapshot.py compare [--root DIR] --base manifest.json [--normalised]
                                                      [--show N] [--detail --against OTHER_ROOT]

Files: every built .ipynb of the tree (keyed by file name, so a notebook may move
to another folder) and every file under dist/ (keyed by its path in dist/).
Normalising: .ipynb -> the code cell's packed text unpacked (_NBZ cargo via
toolkit/shortcell.py, _NBP package via toolkit/paketzelle.py), then canonical JSON;
.json -> canonical JSON; .html/.css/.js/.txt -> trailing blanks dropped.
compare exits 1 when a file differs (raw md5, or normalised md5 with
--normalised), is missing or is new.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {"tests", "dist", ".git", "__pycache__", ".ipynb_checkpoints", "node_modules"}


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path: str, data: object) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False, sort_keys=True)


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def built_files(root: str) -> dict[str, str]:
    """{key: absolute path} of every build output under root."""
    out: dict[str, str] = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for f in files:
            if f.endswith(".ipynb"):
                key = "ipynb/" + f
                if key in out:
                    raise SystemExit(f"two notebooks named {f}: {out[key]} and {os.path.join(base, f)}")
                out[key] = os.path.join(base, f)
    for p in sorted(glob.glob(os.path.join(root, "dist", "**", "*"), recursive=True)):
        if os.path.isfile(p):
            out["dist/" + os.path.relpath(p, os.path.join(root, "dist")).replace(os.sep, "/")] = p
    return out


def _toolkit(root: str):
    tk = os.path.join(root, "toolkit")
    if tk not in sys.path:
        sys.path.insert(0, tk)
    sys.dont_write_bytecode = True
    import paketzelle
    import shortcell
    return shortcell, paketzelle


def normalised(root: str, key: str, data: bytes) -> bytes:
    if key.endswith(".ipynb"):
        shortcell, paketzelle = _toolkit(root)
        nb = json.loads(data)
        for cell in nb.get("cells", []):
            if cell.get("cell_type") != "code":
                continue
            src = "".join(cell.get("source", []))
            parts = {"cell": src, "cargo": shortcell.expand(src) if "_NBZ = " in src else None,
                     "package": paketzelle.unpack(src)}
            cell["source"] = parts
        return json.dumps(nb, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if key.endswith(".json"):
        return json.dumps(json.loads(data), sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if key.endswith((".html", ".css", ".js", ".txt", ".in")):
        text = data.decode("utf-8", "replace")
        return "\n".join(line.rstrip() for line in text.splitlines()).encode("utf-8")
    return data


def manifest(root: str) -> dict[str, dict]:
    res = {}
    for key, path in built_files(root).items():
        data = read_bytes(path)
        res[key] = {"md5": md5(data), "size": len(data), "norm": md5(normalised(root, key, data))}
    return res


def first_difference(a: bytes, b: bytes, width: int = 160) -> str:
    n = next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y), min(len(a), len(b)))
    lo = max(0, n - 60)
    return f"at byte {n}:\n    base: {a[lo:lo + width]!r}\n    now:  {b[lo:lo + width]!r}"


def compare(root: str, base_path: str, normalised_only: bool, show: int) -> int:
    base = load_json(base_path)
    now = manifest(root)
    field = "norm" if normalised_only else "md5"
    same = [k for k in base if k in now and base[k][field] == now[k][field]]
    diff = [k for k in base if k in now and base[k][field] != now[k][field]]
    missing = [k for k in base if k not in now]
    new = [k for k in now if k not in base]
    norm_same = [k for k in diff if base[k]["norm"] == now[k]["norm"]]
    print(f"build snapshot ({field}): {len(base)} files in base, {len(same)} equal, {len(diff)} different "
          f"({len(norm_same)} of them equal after normalising), {len(missing)} missing, {len(new)} new")
    for k in diff[:show]:
        print("  DIFF", k, "(normalised equal)" if k in norm_same else "")
        if k not in norm_same and "--detail" in sys.argv and "--against" in sys.argv:
            other = os.path.join(sys.argv[sys.argv.index("--against") + 1], "dummy")
            old_path = built_files(os.path.dirname(other)).get(k)
            if old_path:
                a = normalised(root, k, read_bytes(old_path))
                b = normalised(root, k, read_bytes(built_files(root)[k]))
                print("   ", first_difference(a, b))
    for k in missing[:show]:
        print("  MISSING", k)
    for k in new[:show]:
        print("  NEW", k)
    return 1 if (diff or missing or new) else 0


def main(argv: list[str]) -> int:
    def opt(flag: str, default: str | None = None) -> str | None:
        return argv[argv.index(flag) + 1] if flag in argv else default

    if not argv or argv[0] not in ("record", "compare"):
        print(__doc__)
        return 2
    root = os.path.abspath(opt("--root", os.path.dirname(os.path.dirname(HERE))))
    if argv[0] == "record":
        m = manifest(root)
        save_json(opt("--out"), m)
        n_ipynb = sum(k.startswith("ipynb/") for k in m)
        print(f"recorded {len(m)} files ({n_ipynb} .ipynb, {len(m) - n_ipynb} in dist/) from {root}")
        return 0
    return compare(root, opt("--base"), "--normalised" in argv, int(opt("--show", "40")))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
