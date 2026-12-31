"""Pictures to step through (frame_player) step in the reader too (track T, package 4, 27.12.2026).

Found by workshop V2 (Praxistest 27.12.): the reader showed only the first frame of a frame_player — in the template
chapter 4 ("step 1 of 3") and in Complex chapters 4 (powers of i, 5 frames) and 6 (Euler, n frames). Already so on
the PC state of 24.12. (frame_player unchanged since Paket 21b, never registered for the reading version).

    python3 tests/regress/reader_frames.py [--dist dist]
  F1  each of the three figures has a control; at its last step the caption of the last frame shows ("step 3 of 3",
      "i⁴ = 1", "360.0°") and the control has as many steps as frames (3, 5, ≥ 3)
  F2  the picture changes when the control moves
  F3  no page errors
  F4  the value beside the control reads "3 of 3" (screen readers get the same text)
exit 0 = READER FRAMES OK."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tests", "reader"))
import reader_snapshot as rs  # noqa: E402

A = sys.argv[1:]
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
CASES = [("vorlage", "k4", 3, "step 3 of 3"), ("complex-numbers", "k4", 5, "i⁴ = 1"), ("complex-numbers", "k6", 3, "360.0°")]
PROBE = r"""(cap) => {
  // every figure with a control: move it to its last step; the frame player is the one that then shows the last caption
  const page = document.querySelector('.l-seite:not([hidden])'), seen = [];
  for (const r of page.querySelectorAll('.l-abb input[type=range]')) {
    const f = r.closest('.l-abb');
    const before = f.innerText;
    r.value = r.max; r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true}));
    const steps = +r.max - +r.min + 1;
    seen.push(steps);
    const val = (r.closest('.l-rz').querySelector('.l-rwert') || {}).textContent;
    if (f.innerText.includes(cap)) return {steps, changed: f.innerText !== before, found: true, seen, val, aria: r.getAttribute('aria-valuetext')};
  }
  return {steps: 0, changed: false, found: false, seen};
}"""
fails = []


def row(name, ok, detail):
    print("%-4s %s  %s" % (name, "ok  " if ok else "RED ", str(detail)[:220]))
    if not ok:
        fails.append(name)


from playwright.sync_api import sync_playwright  # noqa: E402

srv = rs.serve(DIST)
port = srv.server_address[1]
rec = rs.Recorder(DIST, os.path.join(os.environ.get("TMPDIR", "/tmp"), "reader-frames-unused"), [], True)
res, errs = {}, []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"], **({"executable_path": rs.CHROME} if rs.CHROME else {}))
    ctx = rec.context(b, 1366, 768, False, "dark", "en")
    for nb, page, n, cap in CASES:
        pg, e = rec.open_page(ctx, rec.url(port, nb, "en", page))
        pg.evaluate("() => __nbReader.geh(%r, 'abbildung')" % page)
        pg.wait_for_timeout(400)
        res[(nb, page)] = pg.evaluate(PROBE, cap)
        errs += e
        pg.close()
    b.close()
srv.shutdown()
row("F1", all(res[(nb, pg_)]["found"] and (res[(nb, pg_)]["steps"] >= n if pg_ == "k6" else res[(nb, pg_)]["steps"] == n)
              for nb, pg_, n, _ in CASES), {"%s/%s" % k: [v["found"], v["steps"], v["seen"]] for k, v in res.items()})
row("F2", all(res[(nb, pg_)]["changed"] for nb, pg_, _, _ in CASES), {"%s/%s" % k: v["changed"] for k, v in res.items()})
row("F4", all(res[(nb, pg_)].get("val") == "%d of %d" % ((res[(nb, pg_)]["steps"],) * 2) and res[(nb, pg_)]["aria"].endswith(res[(nb, pg_)]["val"])
              for nb, pg_, _, _ in CASES), {"%s/%s" % k: v.get("val") for k, v in res.items()})
row("F3", not errs, "%d page errors %s" % (len(errs), errs[:2]))
print("READER FRAMES OK" if not fails else "READER FRAMES RED: " + ", ".join(fails))
sys.exit(1 if fails else 0)
