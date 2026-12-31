"""Computed-style snapshot of the reader: proof that a CSS refactor changes no style anywhere.

Purpose: track T, package 3 (reader CSS without amplifier selectors). For every notebook and page
(as tests/reader/reader_snapshot.py: k1 … kN, fazit, quellen) at 1366, 1920, 2560 and phone, dark and
light, German, the reader is opened from dist/ and every element inside the reader (and its ::before
and ::after) is read with getComputedStyle. Per page the file keeps one md5 per element (all
properties, in a fixed order) and the element's path, so a difference names the element.

    python3 tests/reader/style_snapshot.py record  --out FILE.json [--dist dist] [--nb a,b] [--quick]
    python3 tests/reader/style_snapshot.py compare --base FILE.json --out NEW.json [--dist dist] [--nb a,b] [--quick]

compare exits 1 when any page has another number of elements or any element another style.
Faster than the picture snapshot and stricter (it sees styles that draw the same pixels).
Needs Playwright with Chromium (DIGICHEM_CHROME).
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reader_snapshot as rs  # noqa: E402  (same server, contexts and settling)

STYLE_JS = r"""() => {
  const app = document.querySelector('.l-app'); if (!app) return null;
  const props = [...getComputedStyle(app)].sort();
  const h = s => { let a = 0x811c9dc5; for (let i = 0; i < s.length; i++) { a ^= s.charCodeAt(i); a = Math.imul(a, 0x01000193) >>> 0; } return a.toString(16); };
  const one = (e, p) => { const c = getComputedStyle(e, p); return props.map(k => c.getPropertyValue(k)).join(';'); };
  const path = e => { const out = []; for (let x = e; x && x !== app.parentNode; x = x.parentElement) {
      let i = 0, y = x; while ((y = y.previousElementSibling)) i++; out.push(x.tagName.toLowerCase() + (x.className && typeof x.className === 'string' ? '.' + x.className.trim().split(/\s+/).join('.') : '') + ':' + i); }
    return out.reverse().join('>'); };
  const els = [app, ...app.querySelectorAll('*')].filter(e => !e.closest('svg') || e.tagName.toLowerCase() === 'svg');
  return els.map(e => [path(e), h(one(e, null) + '|' + one(e, '::before') + '|' + one(e, '::after'))]);
}"""


def run(dist: str, nbs: list[str], quick: bool) -> dict:
    from playwright.sync_api import sync_playwright
    srv = rs.serve(dist)
    port = srv.server_address[1]
    rec = rs.Recorder(dist, os.path.join(os.environ.get("TMPDIR", "/tmp"), "style-snap-unused"), nbs, quick)
    combos = [("de", "1366", "dark"), ("de", "phone", "dark")] if quick else \
        [("de", w, t) for w in rs.WIDTHS for t in ("dark", "light")]
    out: dict[str, list] = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1", "--font-render-hinting=none"],
                              **({"executable_path": rs.CHROME} if rs.CHROME else {}))
        for nb in nbs:
            for lang, width, theme in combos:
                w, h = rs.WIDTHS[width]
                ctx = rec.context(b, w, h, width == "phone", theme, lang)
                pages = [f"k{i}" for i in range(1, rec.chapter_count(ctx, port, nb) + 1)] + ["fazit", "quellen"]
                for page in pages:
                    pg, _ = rec.open_page(ctx, rec.url(port, nb, lang, page))
                    out[f"{nb}/{lang}/{width}/{theme}/{page}"] = pg.evaluate(STYLE_JS)
                    pg.close()
                ctx.close()
            print(f"{nb:<16} {len(out)} pages so far", flush=True)
        b.close()
    srv.shutdown()
    return out


def compare(a: dict, b: dict) -> int:
    bad = 0
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x is None or y is None:
            print("  MISSING/NEW", k); bad += 1; continue
        if len(x) != len(y):
            print(f"  ELEMENTS {k}: {len(x)} -> {len(y)}"); bad += 1; continue
        d = [(p, q) for p, q in zip(x, y) if p != q]
        if d:
            bad += 1
            print(f"  STYLE {k}: {len(d)} elements, first {d[0][0][0][-160:]}")
    n = sum(len(v or []) for v in a.values())
    print(f"style snapshot: {len(a)} pages, {n} elements in base, {bad} pages differ")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    def opt(flag: str, default: str | None = None) -> str | None:
        return argv[argv.index(flag) + 1] if flag in argv else default
    if not argv or argv[0] not in ("record", "compare"):
        print(__doc__); return 2
    dist = os.path.abspath(opt("--dist", os.path.join(rs.ROOT, "dist")))
    import glob
    nbs = [n for n in (opt("--nb", "") or "").split(",") if n] or sorted(
        os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(dist, "inhalt", "*", "aktuell.json")))
    data = run(dist, nbs, "--quick" in argv)
    with open(opt("--out"), "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    if argv[0] == "compare":
        with open(opt("--base"), encoding="utf-8") as fh:
            return compare(json.load(fh), data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
