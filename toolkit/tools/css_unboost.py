"""How much of each amplifier selector does the reader really need? (developer tool, track T packages 3 and 4)

Amplifier = a class repeated in one compound (.nbrw.nbrw.nbrw.l-app): it matches the same elements and only raises
the specificity. For every notebook page (k1 … kN, fazit, quellen) at 1366, 1920, 2560 and phone, dark and light,
the reader is opened from dist/ and every amplified rule of the hull stylesheet is tried with fewer repeats
(CSSStyleRule.selectorText, in the live page): for each element the rule matches and each property the rule
declares, the computed value (also ::before/::after) must stay the same. The smallest repeat count that keeps
every page equal is written per rule. The check is per rule with the others as they are; the result must be
proved as a whole with tests/reader/style_snapshot.py and the picture snapshot.

    python3 toolkit/tools/css_unboost.py --out need.json [--dist dist] [--nb a,b] [--quick]

For a rule that needs its full count the result lists its "rivals" (the rules that win at one repeat less).
toolkit/tools/apply_unboost.py writes the measured counts into the sources. Needs Playwright with Chromium
(DIGICHEM_CHROME) and the reader snapshot helpers in tests/reader/.
"""
from __future__ import annotations

import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests", "reader"))
import reader_snapshot as rs  # noqa: E402

PROBE_JS = r"""() => {
  const sheet = [...document.styleSheets].find(s => /leser\.[0-9a-f]+\.css/.test(s.href || ''));
  if (!sheet) return {error: 'no reader sheet'};
  const AMP = /(\.[\w-]+)(?:\1(?![\w-]))+/g;   // the repeat must end there: .l-rand.l-rand-eigen is no amplifier
  const rules = [];
  const walk = (list, ctx) => { for (const r of list) {
    if (r.type === 1) rules.push([r, ctx]);
    else if (r.cssRules && (r.type !== 4 || matchMedia(r.media.mediaText).matches)) walk(r.cssRules, ctx + '@' + (r.media ? r.media.mediaText : r.type));
  } };
  walk(sheet.cssRules, '');
  const out = {};
  const reduce = (sel, k) => sel.replace(AMP, (m, c) => c.repeat(Math.min(k, m.length / c.length)));
  const maxRep = sel => { let n = 1; for (const m of sel.matchAll(AMP)) n = Math.max(n, m[0].length / m[1].length); return n; };
  const pseudo = sel => /::?(before|after)\b/.test(sel);
  const elsOf = sel => { const parts = []; let d = 0, cur = '';
    for (const ch of sel) { d += (ch === '(') - (ch === ')'); if (ch === ',' && !d) { parts.push(cur); cur = ''; } else cur += ch; }
    parts.push(cur);
    const res = [];
    for (const p of parts) { const pe = (p.match(/::?(before|after)\b/) || [null])[0];
      const base = p.replace(/::?(before|after)\b/, '').trim() || '*';
      let els = []; try { els = [...document.querySelectorAll(base)]; } catch (e) { els = []; }
      for (const e of els) res.push([e, pe ? (pe.startsWith('::') ? pe : ':' + pe) : null]); }
    return res; };
  rules.forEach(([r, ctx], i) => {
    const orig = r.selectorText, n = maxRep(orig);
    if (n < 2) return;
    const props = [...r.style]; if (!props.length) return;
    const targets = elsOf(orig);
    const key = ctx + ' ' + orig;
    if (!targets.length) { out[key] = {n: n, need: 0, matched: 0}; return; }
    const read = () => targets.map(([e, p]) => { const c = getComputedStyle(e, p); return props.map(k => c.getPropertyValue(k)).join(';'); }).join('|');
    const before = read();
    let need = n;
    for (let k = 1; k < n; k++) { r.selectorText = reduce(orig, k); const ok = read() === before; r.selectorText = orig;
      if (ok) { need = k; break; } }
    out[key] = {n: n, need: need, matched: targets.length};
    if (need === n) {          // who wins at one repeat less? the rules that match the element and declare the property
      r.selectorText = reduce(orig, n - 1);
      const rivals = new Set();
      for (const [e, p] of targets) {
        const c0 = getComputedStyle(e, p);
        for (const prop of props) {
          const now = c0.getPropertyValue(prop);
          r.selectorText = orig; const was = getComputedStyle(e, p).getPropertyValue(prop); r.selectorText = reduce(orig, n - 1);
          if (now === was) continue;
          for (const [r2, ctx2] of rules) {
            if (r2 === r || !r2.style.getPropertyValue(prop)) continue;
            const s2 = r2.selectorText.replace(/::?(before|after)\b/g, '');
            let m = false; try { m = e.matches(s2) && (!!p === /::?(before|after)\b/.test(r2.selectorText)); } catch (x) {}
            if (m) rivals.add(prop + ' <- ' + ctx2 + ' ' + r2.selectorText + (r2.style.getPropertyPriority(prop) ? ' !important' : ''));
          }
        }
        if (rivals.size) break;
      }
      r.selectorText = orig;
      out[key].rivals = [...rivals].slice(0, 8);
    }
  });
  return out;
}"""


def main(argv: list[str]) -> int:
    def opt(flag, default=None):
        return argv[argv.index(flag) + 1] if flag in argv else default
    from playwright.sync_api import sync_playwright
    dist = os.path.abspath(opt("--dist", os.path.join(rs.ROOT, "dist")))
    nbs = [n for n in (opt("--nb", "") or "").split(",") if n] or sorted(
        os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(dist, "inhalt", "*", "aktuell.json")))
    quick = "--quick" in argv
    combos = [("de", "1366", "dark"), ("de", "phone", "dark")] if quick else \
        [("de", w, t) for w in rs.WIDTHS for t in ("dark", "light")]
    srv = rs.serve(dist)
    port = srv.server_address[1]
    rec = rs.Recorder(dist, os.path.join(os.environ.get("TMPDIR", "/tmp"), "unboost-unused"), nbs, quick)
    need: dict[str, dict] = {}
    pages = 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1", "--font-render-hinting=none"],
                              **({"executable_path": rs.CHROME} if rs.CHROME else {}))
        for nb in nbs:
            for lang, width, theme in combos:
                w, h = rs.WIDTHS[width]
                ctx = rec.context(b, w, h, width == "phone", theme, lang)
                for page in [f"k{i}" for i in range(1, rec.chapter_count(ctx, port, nb) + 1)] + ["fazit", "quellen"]:
                    pg, _ = rec.open_page(ctx, rec.url(port, nb, lang, page))
                    res = pg.evaluate(PROBE_JS)
                    pages += 1
                    pg.close()
                    if "error" in res:
                        raise SystemExit(res["error"])
                    for k, v in res.items():
                        d = need.setdefault(k, {"n": v["n"], "need": 0, "pages_matched": 0})
                        d["need"] = max(d["need"], v["need"])
                        d["pages_matched"] += bool(v["matched"])
                        for x in v.get("rivals", []):
                            if x not in d.setdefault("rivals", []):
                                d["rivals"].append(x)
                ctx.close()
            print(f"{nb:<16} {pages} pages", flush=True)
        b.close()
    srv.shutdown()
    with open(opt("--out"), "w", encoding="utf-8") as fh:
        json.dump({"pages": pages, "rules": need}, fh, indent=1, ensure_ascii=False)
    hist: dict[str, int] = {}
    for v in need.values():
        step = f"{v['n']}->{v['need']}"
        hist[step] = hist.get(step, 0) + 1
    print(f"{len(need)} amplified rules (in matching media) over {pages} pages; "
          f"repeats before->needed: {dict(sorted(hist.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
