"""The German source page and the notebook's entry in the catalogue speak German (track T, 28.12.2026).

    python3 tests/regress/german_source_page.py [--dist dist]
  G1  no keyword of the source page is left in English
  G2  "1 Programmieraufgabe", never "1 Programmieraufgaben"
  G3  a mathematical symbol keeps its case at the start of a row ("x ist ein Element", not "X ist")
  G4  what the website's catalogue and start page take from the German reading version is German: title, the sentence under
      it (lead), series, goals, chapter names, figure names. Compared with the English version; equal is wrong, except names
  G5  the English version of the template has no German words (sources, comments in the code)
red on bbc47f0: G4 (lead of Sets), G5. red on 98b61b6: G1 in four notebooks, G2 start-here, G3 sets. exit 0 = OK."""
import glob
import html
import json
import os
import re
import sys

A = sys.argv[1:]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIST = os.path.abspath(A[A.index("--dist") + 1]) if "--dist" in A else os.path.join(ROOT, "dist")
ENGLISH = r"\b(sets|guided tour|law of|impedance|biophysics|modeling|pharmacokinetics|calibration|numbers|function|learning)\b"
SAME = {"Attention", "Monte-Carlo", "Pascal"}      # the same word in both languages
plain = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def entry(path):
    """The pieces digi-app reads (server/digi/reader/start_page.py), plus the series line."""
    with open(path, encoding="utf-8") as fh:
        s = fh.read()
    out = {}
    m = re.search(r"<script[^>]*data-nbrw-leser[^>]*>(.*?)</script>", s, re.S) or re.search(r'data-nbrw-leser="([^"]*)"', s)
    if m:
        for i, c in enumerate(json.loads(html.unescape(m.group(1))).get("kapitel") or []):
            out["chapter %d" % (i + 1)], out["figure %d" % (i + 1)] = c.get("titel") or "", c.get("figur") or ""
    m = re.search(r'class="nbr-nbtitle-lead"[^>]*>(.*?)</div>', s, re.S)
    out["lead"] = plain(m.group(1)) if m else ""
    m = re.search(r"(?:What you will be able to do|Was du danach kannst)</span></h3>(.*?)</details>", s[:400000], re.S)
    for i, row in enumerate(re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S) if m else []):
        out["goal %d" % (i + 1)] = plain((re.findall(r"<td[^>]*>(.*?)</td>", row, re.S) or [""])[-1])
    return out


bad = {"G1": [], "G2": [], "G3": [], "G4": [], "G5": []}
files = sorted(glob.glob(os.path.join(DIST, "inhalt", "*", "*", "lesefassung.de.html")))
for f in files:
    nb = f.split(os.sep)[-3]
    with open(f, encoding="utf-8") as fh:
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fh.read())))
    row = re.search(r"Schlagwörter (.{0,300}?) Inhaltliche Quelle", t)
    if not row or re.search(ENGLISH, row.group(1)):
        bad["G1"].append("%s: %s" % (nb, row.group(1)[:120] if row else "no row"))
    if re.search(r"(?<!\d)1 Programmieraufgaben", t):
        bad["G2"].append(nb)
    if "X ist ein Element" in t:
        bad["G3"].append(nb)
    de, en = entry(f), entry(f.replace(".de.html", ".en.html"))
    if not de["lead"] or not any(k.startswith("goal") for k in de) or not any(k.startswith("chapter") for k in de):
        bad["G4"].append("%s: lead, goals or chapters not found" % nb)
    bad["G4"] += ["%s %s: %s" % (nb, k, x[:70]) for k, x in de.items() if x and x == en.get(k) and re.search(r"[A-Za-z]{4}", x) and x not in SAME]
    with open(os.path.join(os.path.dirname(f), "meta.json"), encoding="utf-8") as fh:
        t = json.load(fh)["title"]
    if t["de"] == t["en"]:
        bad["G4"].append("%s title: %s" % (nb, t["de"]))
    if nb == "vorlage":
        with open(f.replace(".de.html", ".en.html"), encoding="utf-8") as fh:
            t = plain(fh.read())
        bad["G5"] += sorted(set(re.findall(r"Autor:in|Zweite Quelle|Verlag/Zeitschrift|Abstand zum Ziel|wächst|gib a·x", t)))
for k, v in bad.items():
    print("%-4s %s  %s" % (k, "RED " if v or not files else "ok  ", v or "%d notebooks" % len(files)))
print("GERMAN SOURCE PAGE " + ("RED" if any(bad.values()) or not files else "OK"))
sys.exit(1 if any(bad.values()) or not files else 0)
