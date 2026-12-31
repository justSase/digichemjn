"""Every control block of the sources reaches the reader and does something (track T, 27.12.2026).

Wanted = the calls of slider_plot( and frame_player( in the chapter files a notebook.toml lists (parsed with ast, so the
test does not depend on the build). Actual = the control blocks (.l-regler-box) of the chapter page whose controls all
change the block's own picture, values or caption.

    python3 tests/regress/reader_controls.py [--dist dist] [--nb a,b]
  C1  per chapter as many control blocks in the reader as in the source
  C2  every control of every block changes its own picture block, and no other block of the chapter
  C3  the Python program of a block (daten.json regler[nr].live) has the parameters of its controls (same number)
  C4  no page errors
  C5  no caption repeats a value of its own block (the board writes its values itself, a caption would go stale)
Red on 1.93 (frame_player in template 4, Complex 4 and 6; the second figure of ML 9), red on aaa7e56 (there the old
sliders of the three chapters were lost instead). exit 0 = READER CONTROLS OK."""
import ast
import os
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tests", "reader"))
import reader_snapshot as rs  # noqa: E402

A = sys.argv[1:]
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
ONLY = A[A.index("--nb") + 1].split(",") if "--nb" in A else None
fails = []


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", detail), flush=True)
    if not ok:
        fails.append(name)


def wanted(nb):
    """[blocks per chapter] from the sources."""
    folder = os.path.join(ROOT, "notebooks", nb)
    with open(os.path.join(folder, "notebook.toml"), "rb") as f:
        conf = tomllib.load(f)
    out = []
    for name in conf["content"]:
        path = os.path.join(folder, "chapters", os.path.basename(name))
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        out.append((os.path.basename(name), sum(isinstance(n, ast.Call) and getattr(n.func, "id", "") in ("slider_plot", "frame_player")
                                                for n in ast.walk(tree))))
    return out


PROBE = r"""async (page) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  __nbReader.geh(page); await sleep(300);
  const el = document.querySelector('.l-seite[data-seite="' + page + '"]') || document.querySelector('.l-seite:not([hidden])');
  const boxes = [...el.querySelectorAll('.l-regler-box')];
  const part = b => { const o = []; let x = b.previousElementSibling;
    while (x && !x.matches('.l-regler-box,.l-abb-fuss,.l-kopfz')) { o.push(x); if (x.matches('.l-abb-bild')) break; x = x.previousElementSibling; } return o; };
  const strip = h => h.replace(/ (id|style|viewBox|font-size)="[^"]*"/g, '');
  const state = b => strip(part(b).map(x => x.outerHTML).join(''));
  const R = (window.DIGICHEMJN && window.DIGICHEMJN.daten || {}).regler || [], res = [];
  for (const b of boxes) {
    const dead = [], cross = [], cond = [], ctl = [...b.querySelectorAll('.l-rz')];
    const me = part(b), cap = me.find(x => x.matches('.l-abb-text')), vals = me.filter(x => x.matches('.l-ablesen')).map(x => x.innerText).join(' ');
    const twice = !!(cap && !cap.hidden && cap.innerText.trim() && vals.includes(cap.innerText.trim()));      // before any move
    // targets of one control: every other option of a menu, or min, middle and max of a slider
    const moves = z => { const seg = [...z.querySelectorAll('.l-segb')], r = z.querySelector('input[type=range]');
      if (seg.length) return seg.map((_, k) => () => z.querySelectorAll('.l-segb')[k].click());
      return r ? [r.min, (+r.min + +r.max) / 2, r.max].map(v => () => { r.value = v; r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})); }) : []; };
    const works = async (z, name) => { let hit = false;
      for (const go of moves(z)) { const before = state(b), others = boxes.filter(x => x !== b).map(state);
        go(); await sleep(90);
        if (state(b) !== before) hit = true;
        if (boxes.filter(x => x !== b).map(state).some((s, i) => s !== others[i])) cross.push(name); }
      return hit; };
    for (const z of ctl) {
      const name = (z.querySelector('.l-rname') || {}).textContent || '?';
      let hit = await works(z, name);
      // a control may matter only for some settings of the others (Sets 5: density has no effect on the integers)
      for (const o of ctl) { if (hit || o === z) continue; for (const go of moves(o)) { go(); await sleep(90); if (await works(z, name)) { hit = true; cond.push(name); break; } } }
      if (!hit) dead.push(name);
    }
    const nr = b.getAttribute('data-nr'), live = nr === null ? null : ((R.find(x => +x.nr === +nr) || {}).live || null);
    const ps = live && live.params;
    res.push({n: ctl.length, dead, cross, cond, nr, params: ps ? ps.length : null, twice});
  }
  return res;
}"""


from playwright.sync_api import sync_playwright  # noqa: E402

nbs = ONLY or sorted(d for d in os.listdir(os.path.join(DIST, "inhalt")) if os.path.isdir(os.path.join(ROOT, "notebooks", d)))
srv = rs.serve(DIST)
port = srv.server_address[1]
rec = rs.Recorder(DIST, os.path.join(os.environ.get("TMPDIR", "/tmp"), "reader-controls-unused"), nbs, True)
lost, dead, wrong, errs, cond, twice, n_want, n_got = [], [], [], [], [], [], 0, 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": rs.CHROME} if rs.CHROME else {}))
    ctx = rec.context(b, 1366, 768, False, "dark", "de")
    for nb in nbs:
        w = wanted(nb)
        count = rec.chapter_count(ctx, port, nb)
        got_nb = 0
        for i, (name, want) in enumerate(w, 1):
            n_want += want
            if i > count:
                got = []
            else:
                pg, e = rec.open_page(ctx, rec.url(port, nb, "de", "k%d" % i))
                got = pg.evaluate(PROBE, "k%d" % i)
                errs += e
                pg.close()
            got_nb += len(got)
            if len(got) != want:
                lost.append("%s k%d (%s): source %d, reader %d" % (nb, i, name, want, len(got)))
            for g in got:
                if g["dead"] or not g["n"]:
                    dead.append("%s k%d: %s" % (nb, i, g["dead"] or "no control"))
                cond += ["%s k%d %s" % (nb, i, c) for c in g["cond"]]
                if g["twice"]:
                    twice.append("%s k%d" % (nb, i))
                if g["cross"]:
                    dead.append("%s k%d: %s moves another block" % (nb, i, g["cross"]))
                if g["nr"] is None or (g["params"] is not None and g["params"] != g["n"]):
                    wrong.append("%s k%d: nr %s, %s controls, program has %s" % (nb, i, g["nr"], g["n"], g["params"]))
        n_got += got_nb
        print("     %-16s source %2d, reader %2d" % (nb, sum(x[1] for x in w), got_nb), flush=True)
    b.close()
srv.shutdown()
row("C1", not lost, "source %d, reader %d blocks%s" % (n_want, n_got, (" · " + " · ".join(lost)) if lost else ""))
row("C2", not dead, "controls without effect or on the wrong block: %d %s · only with some settings of the others: %s" % (len(dead), dead[:5], cond or "none"))
row("C3", not wrong, "blocks without the matching Python program number: %d %s" % (len(wrong), wrong[:4]))
row("C4", not errs, "%d page errors %s" % (len(errs), errs[:2]))
row("C5", not twice, "captions that repeat a value: %d %s" % (len(twice), twice[:4]))
print("READER CONTROLS OK" if not fails else "READER CONTROLS RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
