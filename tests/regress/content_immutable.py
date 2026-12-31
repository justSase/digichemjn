"""A published content folder never changes under the same number (track T, package 4, 27.12.2026).

The server sends dist/inhalt/<id>/<v>/ as immutable for a year (digi-app digi/reader/entrance.py). 1.92 changed
three times in December without a new number, so browsers kept the old reader. toolkit/published.json holds the md5
of every version that went to the PC; the build (paket.inhalt_pruefen) stops when a recorded version comes out different.

    python3 tests/regress/content_immutable.py
  I1  paket.inhalt_pruefen: a recorded folder with other content stops the build; the same content and an unrecorded
      version pass (red on bd4cedd: no such check, the build wrote 1.92 anew)
  I2  toolkit/published.json records the six notebooks at 1.92 (the PC state of 24.12.)
  I3  every content folder of this tree's dist/ that is recorded has its recorded content
exit 0 = CONTENT IMMUTABLE OK."""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
fails = []


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", detail))
    if not ok:
        fails.append(name)


try:
    import paket
    check, md5 = paket.inhalt_pruefen, paket.inhalt_md5
except (ImportError, AttributeError) as exc:
    check = md5 = None
    row("I1", False, "no content check in toolkit/paket.py (%s)" % exc)
if check:
    tmp = tempfile.mkdtemp()
    try:
        folder = os.path.join(tmp, "x", "1.0")
        os.makedirs(folder)
        with open(os.path.join(folder, "meta.json"), "w") as f:
            f.write('{"toolkit": "a"}')
        rec = os.path.join(tmp, "published.json")
        with open(rec, "w") as f:
            json.dump({"inhalt": {"x/1.0": md5(folder), "y/2.0": "0" * 32}}, f)
        same = check("x", "1.0", folder, rec) == md5(folder)
        unknown = bool(check("z", "1.0", folder, rec))
        with open(os.path.join(folder, "meta.json"), "w") as f:
            f.write('{"toolkit": "b"}')
        try:
            check("x", "1.0", folder, rec)
            stops = False
        except RuntimeError as exc:
            stops = "NB_VERSION" in str(exc)
        row("I1", same and unknown and stops, "same passes %s, unrecorded passes %s, changed stops %s" % (same, unknown, stops))
    finally:
        shutil.rmtree(tmp)
try:
    with open(os.path.join(ROOT, "toolkit", "published.json"), encoding="utf-8") as f:
        known = json.load(f).get("inhalt", {})
except FileNotFoundError:
    known = {}
ids = ("complex-numbers", "intro-modeling", "ml-llm-ai", "sets", "start-here", "vorlage")
row("I2", all("%s/1.92" % i in known for i in ids), "%d recorded versions, 1.92 for %d of 6 notebooks"
    % (len(known), sum("%s/1.92" % i in known for i in ids)))
root, seen, bad = os.path.join(ROOT, "dist", "inhalt"), 0, []
if md5 and os.path.isdir(root):
    for nb_id in sorted(os.listdir(root)):
        for v in sorted(os.listdir(os.path.join(root, nb_id))):
            folder = os.path.join(root, nb_id, v)
            if os.path.isdir(folder) and "%s/%s" % (nb_id, v) in known:
                seen += 1
                if md5(folder) != known["%s/%s" % (nb_id, v)]:
                    bad.append("%s/%s" % (nb_id, v))
row("I3", not bad, "%d recorded folders in dist/, %d different%s" % (seen, len(bad), (": " + ", ".join(bad)) if bad else ""))
print("CONTENT IMMUTABLE OK" if not fails else "CONTENT IMMUTABLE RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
