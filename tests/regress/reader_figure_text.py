"""No text leaves its picture, its legend box or runs into another text, in any figure (track T, 27.12.2026).

    python3 tests/regress/reader_figure_text.py [--dist dist] [--nb a,b] [--known start-here] [--json out.json]
Every figure of every chapter at 1366 px and on the phone, dark and light; every picture at its start and with each
control at its first and last step.
  T1  no svg text is cut, leaves the figure card at the side or lies on the values above or the controls below (> 1.5 px)
  T2  no text that starts inside a legend frame or text box runs out of it
  T3  no two visible texts on top of each other (more than 15 % of the smaller one, line height without the leading)
  T4  no figure text smaller than 14 px on the screen (the target is 14.5)
  T5  every clip path of a picture is in the picture itself (one of a hidden chapter does not clip: lines run out of the frame)
  --known  notebooks that are only reported (being rebuilt), not counted
exit 0 = READER FIGURE TEXT OK."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tests", "reader"))
import reader_snapshot as rs  # noqa: E402

A = sys.argv[1:]
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
KNOWN = A[A.index("--known") + 1].split(",") if "--known" in A else []
PROBE = r"""async (page) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const el = document.querySelector('.l-seite[data-seite="' + page + '"]'), found = {};
  const look = (label) => {
    [...el.querySelectorAll('.l-abb-bild')].forEach((bild, bi) => {
      const svg = bild.querySelector('svg'); if (!svg || !svg.getClientRects().length) return;
      const B = svg.getBoundingClientRect();
      const T = [...svg.querySelectorAll('text')].filter(t => t.textContent.trim() && t.getClientRects().length && getComputedStyle(t).visibility !== 'hidden' && +getComputedStyle(t).opacity > 0.05)
        .map(t => { const r = t.getBoundingClientRect(), fs = Math.min(r.width, r.height), up = r.height > r.width * 1.2 && t.textContent.trim().length > 2;
          // without the leading: glyphs fill about 72 % of the line box
          const cut = (up ? r.width : r.height) * 0.14;
          return {t, s: t.textContent.trim(), l: r.left + (up ? cut : 0), r: r.right - (up ? cut : 0), o: r.top + (up ? 0 : cut), u: r.bottom - (up ? 0 : cut)}; });
      const add = (k, m) => { const key = k + ' | ' + bi + ' | ' + m; (found[key] = found[key] || []).push(label); };
      for (const x of T) { const m = x.t.getScreenCTM(), px = parseFloat(getComputedStyle(x.t).fontSize) * Math.hypot(m.a, m.b); if (px < 14) add('T4', x.s.slice(0, 24) + ' ' + px.toFixed(1) + ' px'); }
      // harm = cut (the svg clips), out of the card at the side, or on the values above / the caption and controls below
      for (const e of svg.querySelectorAll('[clip-path]')) { const m = /#([^"')]+)/.exec(e.getAttribute('clip-path')), c = m && document.getElementById(m[1]);
        if (!c || !svg.contains(c)) { add('T5', 'clip path of another picture'); break; } }
      const C = bild.closest('.l-abb').getBoundingClientRect(), clip = getComputedStyle(svg).overflow !== 'visible';
      const vis = x => x && !x.hidden && x.getClientRects().length && x.getBoundingClientRect().height > 1;
      let up = bild.previousElementSibling, dn = bild.nextElementSibling; while (up && !vis(up)) up = up.previousElementSibling; while (dn && !vis(dn)) dn = dn.nextElementSibling;
      const top = clip ? B.top : up ? up.getBoundingClientRect().bottom : C.top, bot = clip ? B.bottom : dn ? dn.getBoundingClientRect().top : C.bottom, L = clip ? B.left : C.left, R = clip ? B.right : C.right;
      for (const x of T) { const d = Math.max(L - x.l, x.r - R, top - x.o, x.u - bot); if (d > 1.5) add('T1', x.s.slice(0, 40) + ' ' + d.toFixed(0) + ' px'); }
      // a rounded box (legend frame, text box; the build drops the group ids): a text that starts in it must end in it
      for (const f of svg.querySelectorAll('path')) { if (!/Q[^z]*z/i.test(f.getAttribute('d') || '') || f.closest('defs')) continue;
        const F = f.getBoundingClientRect(); if (F.width < 20 || F.height < 8) continue;
        for (const x of T) { const cy = (x.o + x.u) / 2; if (x.l < F.left - 1 || x.l > F.right || cy < F.top || cy > F.bottom) continue;
          const d = Math.max(x.r - F.right, F.top - x.o, x.u - F.bottom); if (d > 1.5) add('T2', x.s.slice(0, 40) + ' ' + d.toFixed(0) + ' px'); } }
      for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { const a = T[i], b = T[j];
        const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.u, b.u) - Math.max(a.o, b.o); if (w <= 0 || h <= 0) continue;
        const m = Math.min((a.r - a.l) * (a.u - a.o), (b.r - b.l) * (b.u - b.o)); if (w * h > 0.15 * m) add('T3', a.s.slice(0, 24) + ' × ' + b.s.slice(0, 24) + ' ' + Math.round(w * h / m * 100) + ' %'); }
    });
  };
  look('start');
  for (const box of el.querySelectorAll('.l-regler-box')) for (const z of box.querySelectorAll('.l-rz')) {
    const r = z.querySelector('input[type=range]'), n = z.querySelectorAll('.l-segb').length, nm = (z.querySelector('.l-rname') || {}).textContent || '';
    const v0 = r && r.value, s0 = [...z.querySelectorAll('.l-segb')].findIndex(s => s.getAttribute('aria-pressed') === 'true');
    const set = v => { r.value = v; r.dispatchEvent(new Event('input', {bubbles: true})); };
    if (n) { for (let k = 0; k < n; k++) { z.querySelectorAll('.l-segb')[k].click(); await sleep(90); look(nm + '=' + z.querySelectorAll('.l-segb')[k].textContent); } if (s0 >= 0) z.querySelectorAll('.l-segb')[s0].click(); }
    else if (r) { for (const v of [r.min, r.max]) { set(v); await sleep(90); look(nm + '=' + v); } set(v0); }
    await sleep(60);
  }
  return found;
}"""
from playwright.sync_api import sync_playwright  # noqa: E402

nbs = A[A.index("--nb") + 1].split(",") if "--nb" in A else sorted(os.listdir(os.path.join(DIST, "inhalt")))
srv = rs.serve(DIST)
port = srv.server_address[1]
rec = rs.Recorder(DIST, os.path.join(os.environ.get("TMPDIR", "/tmp"), "reader-text-unused"), nbs, True)
hits, errs = {}, []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": rs.CHROME} if rs.CHROME else {}))
    for nm, w, h, ph in (("1366", 1366, 768, False), ("phone", 390, 844, True)):
        for theme in ("dark", "light"):
            ctx = rec.context(b, w, h, ph, theme, "de")
            for nb in nbs:
                for i in range(1, rec.chapter_count(ctx, port, nb) + 1):
                    pg, e = rec.open_page(ctx, rec.url(port, nb, "de", "k%d" % i))
                    errs += e
                    for key, where in pg.evaluate(PROBE, "k%d" % i).items():
                        hits.setdefault("%s k%d | %s" % (nb, i, key), {}).setdefault(nm, set()).update("%s %s" % (theme, x) for x in where)
                    pg.close()
            ctx.close()
    b.close()
srv.shutdown()
if "--json" in A:
    with open(A[A.index("--json") + 1], "w", encoding="utf-8") as f:
        json.dump({k: {w: sorted(x) for w, x in v.items()} for k, v in sorted(hits.items())}, f, indent=1, ensure_ascii=False)
fails = []
for t, what in (("T1", "texts cut or on their neighbours"), ("T2", "legend texts outside the frame"), ("T3", "texts on top of each other"), ("T4", "texts under 14 px on the screen"), ("T5", "pictures that are clipped by another picture")):
    all_ = sorted(k for k in hits if " | %s | " % t in k)
    count = [k for k in all_ if k.split(" k")[0] not in KNOWN]
    for k in count[:12]:
        print("     · %s  [%s]" % (k, ", ".join("%s: %d states" % (w, len(x)) for w, x in hits[k].items())))
    print("%-4s %s  %s: %d%s" % (t, "RED " if count else "ok  ", what, len(count), (" (+%d known in %s)" % (len(all_) - len(count), ",".join(KNOWN))) if KNOWN else ""))
    if count:
        fails.append(t)
if errs:
    fails.append("page errors %d" % len(errs))
print("READER FIGURE TEXT OK" if not fails else "READER FIGURE TEXT RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
