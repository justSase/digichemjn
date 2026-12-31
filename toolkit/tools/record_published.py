"""Record the content folders that go to the PC as published (developer tool, track T package 4, 27.12.2026).

dist/inhalt/<id>/<v>/ is served as immutable for a year (digi-app digi/reader/entrance.py). Once a version has left
the container (Einspiel-Paket to Dev), its content must never change under the same number. This tool writes the md5
of every content folder of a built dist/ into toolkit/published.json; the build (paket.inhalt_pruefen) then stops when a
recorded version would come out different. An entry is never overwritten: a differing folder is an error.

    python3 toolkit/tools/record_published.py <dist> [--dry]
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import paket  # noqa: E402


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    dist = args[0]
    try:
        with open(paket.PUBLISHED, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        data = {}
    known = data.setdefault("inhalt", {})
    root = os.path.join(dist, "inhalt")
    new, same, bad = [], 0, []
    for nb_id in sorted(os.listdir(root)):
        for v in sorted(os.listdir(os.path.join(root, nb_id))):
            folder = os.path.join(root, nb_id, v)
            if not os.path.isdir(folder):
                continue
            key, got = f"{nb_id}/{v}", paket.inhalt_md5(folder)
            if key not in known:
                known[key] = got
                new.append(key)
            elif known[key] == got:
                same += 1
            else:
                bad.append(key)
    for key in bad:
        print(f"DIFFERENT from the record (raise NB_VERSION): {key}")
    print(f"recorded {len(new)} new, {same} the same, {len(bad)} different")
    if bad:
        return 1
    if new and "--dry" not in argv:
        data["inhalt"] = dict(sorted(known.items()))
        with open(paket.PUBLISHED, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
