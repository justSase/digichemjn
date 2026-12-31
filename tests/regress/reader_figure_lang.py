"""No English words in the figures of the German reader (track T, 27.12.2026).

The German and the English reader show the same figures; a text with a real word that reads the same in both was not
translated. Looked at: texts in the picture, names of the values above, captions, names and options of the controls,
at the start and with each control at its first and last step.

    python3 tests/regress/reader_figure_lang.py [--dist dist] [--nb a,b] [--known start-here]
  G1  no word of three or more letters is the same in both languages, except SAME (names, symbols, words German shares)
exit 0 = READER FIGURE LANG OK."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tests", "reader"))
import reader_snapshot as rs  # noqa: E402

A = sys.argv[1:]
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
KNOWN = A[A.index("--known") + 1].split(",") if "--known" in A else []
from _same_words import SAME  # noqa: E402
PROBE = r"""async (page) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const el = document.querySelector('.l-seite[data-seite="' + page + '"]'), out = new Set();
  const look = () => el.querySelectorAll('.l-abb-bild svg text, .l-ablesen .l-zahl span, .l-ablesen .l-wort b, .l-abb-text, .l-rname, .l-segb, .l-abb-t').forEach(t => {
    if (!t.getClientRects().length) return;      // the markup carries both languages, the other one hidden
    const s = (t.ownerSVGElement ? t.textContent : t.innerText).trim().replace(/\s+/g, ' '); if (s) out.add(s); });
  look();
  for (const z of el.querySelectorAll('.l-rz')) { const r = z.querySelector('input[type=range]'), n = z.querySelectorAll('.l-segb').length;
    if (n) for (let k = 0; k < n; k++) { z.querySelectorAll('.l-segb')[k].click(); await sleep(80); look(); }
    else if (r) { const v0 = r.value; for (const v of [r.min, r.max, v0]) { r.value = v; r.dispatchEvent(new Event('input', {bubbles: true})); await sleep(80); look(); } } }
  return [...out];
}"""
from playwright.sync_api import sync_playwright  # noqa: E402

nbs = A[A.index("--nb") + 1].split(",") if "--nb" in A else sorted(os.listdir(os.path.join(DIST, "inhalt")))
srv = rs.serve(DIST)
port = srv.server_address[1]
rec = rs.Recorder(DIST, os.path.join(os.environ.get("TMPDIR", "/tmp"), "reader-lang-unused"), nbs, True)
hits, n = [], 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": rs.CHROME} if rs.CHROME else {}))
    for nb in nbs:
        both = {}
        for lang in ("de", "en"):
            ctx = rec.context(b, 1366, 768, False, "dark", lang)
            for i in range(1, rec.chapter_count(ctx, port, nb) + 1):
                pg, _ = rec.open_page(ctx, rec.url(port, nb, lang, "k%d" % i))
                both[(lang, i)] = set(pg.evaluate(PROBE, "k%d" % i))
                pg.close()
            ctx.close()
        for i in range(1, 1 + max(k[1] for k in both)):
            n += len(both[("de", i)])
            words_en = {w.lower() for t in both[("en", i)] for w in re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", t)}
            for t in sorted(both[("de", i)]):
                bad = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", t) if w.lower() in words_en and w.lower() not in SAME]
                if bad:
                    hits.append("%s k%d: %s  (%s)" % (nb, i, t[:70], ", ".join(bad)))
    b.close()
srv.shutdown()
known = [h for h in hits if h.split(" k")[0] in KNOWN]
hits = [h for h in hits if h not in known]
for h in known:
    print("     (known) " + h)
for h in hits[:40]:
    print("     · " + h)
print("%-4s %s  %d texts, with a word that is the same in English: %d" % ("G1", "ok  " if not hits else "RED ", n, len(hits)))
print("READER FIGURE LANG OK" if not hits else "READER FIGURE LANG RED: G1")
sys.exit(1 if hits else 0)
