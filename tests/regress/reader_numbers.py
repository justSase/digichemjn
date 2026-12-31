"""The numbers of a figure (Sase 28.12.2026: table without horizontal rules, sensible order).

N1  they stand below the picture and above the controls, at every width
N2  no rule between the rows, nothing runs out of the table or over a neighbour
N3  no number that already stands at its slider
N4  moving every control through its range moves neither the picture nor the controls (2 px: Sets 6 on the phone has other
    axis numbers for the product, its picture is 1.6 px higher)
N5  the browser's plan and the Python picture show the same names and values in the same order
N6  no picture carries its changing numbers in a title of matplotlib

Against 1.94: --dist <dist of 1.94> --hull 2026-12-27b.
python3 tests/regress/reader_numbers.py [--dist DIR] [--nb a,b] [--list]      --list prints the order of every figure"""
import sys

from _reader_pages import NBS, SIZES, pages

LOOK = r"""async (page) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), S = [...document.querySelectorAll('.l-seite')].find(s => s.getClientRects().length);
  const T = {N1: [], N2: [], N3: [], N4: [], N5: [], N6: [], list: []}, box = e => e.getBoundingClientRect(), text = e => (e.textContent || '').replace(/\s+/g, ' ').trim();
  if (!S) return T;
  const digits = x => x.replace(/[^\d,.\u2212-]/g, '').replace(/\u2212/g, '-');
  async function first(sl) {      // the picture and numbers Python drew for the start value
    const z = sl.getAttribute('data-z'); if (!z) return null;
    const u = Uint8Array.from(atob(z), c => c.charCodeAt(0));
    const j = JSON.parse(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).text());
    const t = document.createElement('template'); t.innerHTML = j.f[0]; const out = [];
    t.content.querySelectorAll('.nbr-nbread').forEach(r => [...r.children].forEach(s => { const b = s.querySelector('b'); if (!b) return;
      const k = s.querySelector('.nbr-nbread-k'); out.push([k ? text(k) : '', digits(text(b)).replace(/\./g, ',')]); }));
    return out; }
  for (const f of S.querySelectorAll('.l-abb')) for (const pic of f.querySelectorAll('.l-abb-bild')) {      // every picture, also one without a table (1.94 had none in Machine Learning)
    const svgTitle = [...pic.querySelectorAll('svg text')].map(text).filter(t => /\b(MSE|k-means|k-Means|accuracy|Treffsicherheit|Token-IDs|token ids)\b.*\d|^y = |^\u03c3\(/.test(t)); if (svgTitle.length) T.N6.push(page + ' ' + f.id.slice(-12) + ': ' + svgTitle[0]); }
  for (const f of S.querySelectorAll('.l-abb')) for (const tab of f.querySelectorAll('.l-ablesen')) {
    if (!tab.children.length) continue;
    tab.scrollIntoView({block: 'center'}); await sleep(60);
    const id = page + ' ' + f.id.slice(-12), kids = [...f.children], at = kids.indexOf(tab), up = kids.slice(0, at).reverse().find(x => x.matches('.l-abb-bild')), after = kids.slice(at + 1);
    // up to 1.94 the numbers stood above their picture: N1 says so, and N2 to N6 look at that figure all the same
    const above = !up || kids.slice(0, at).filter(x => x.matches('.l-ablesen')).length >= kids.slice(0, at).filter(x => x.matches('.l-abb-bild')).length;
    const pic = above ? after.find(x => x.matches('.l-abb-bild')) || up : up;
    let ctl = after.slice(above ? after.indexOf(pic) + 1 : 0).find(x => x.matches('.l-regler-box,.l-abb-bild')); if (ctl && !ctl.matches('.l-regler-box')) ctl = null;
    if (!pic || above || box(tab).top < box(pic).bottom - 1) { T.N1.push(id + ': not below its picture'); if (!pic) continue; }
    if (ctl && !above && box(ctl).left < box(tab).right && box(ctl).right > box(tab).left && box(ctl).top < box(tab).bottom - 1) T.N1.push(id + ': below the controls');
    const rows = [...tab.children];
    if ([tab, ctl, ...rows, ...tab.querySelectorAll('b,span')].some(x => x && ['borderTopWidth', 'borderBottomWidth'].some(k => parseFloat(getComputedStyle(x)[k])))) T.N2.push(id + ': rule');
    const drawn = () => { const R = []; tab.querySelectorAll('b,span').forEach(x => { if (!text(x) || !x.getClientRects().length) return; const r = document.createRange(); r.selectNodeContents(x); R.push([text(x), box(r)]); });
      R.forEach(([t, r], i) => { if (r.right > box(tab).right + 1 || r.left < box(tab).left - 1) T.N2.push(id + ' out: ' + t);
        R.slice(i + 1).forEach(([u, q]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 1 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 3) T.N2.push(id + ' ' + t + ' on ' + u); }); }); };
    drawn();
    const controls = ctl ? [...ctl.querySelectorAll('.l-rz')].map(z => [text(z.querySelector('.l-rname') || z), text(z.querySelector('.l-rwert') || document.createElement('i'))]) : [];
    const shown = rows.map(d => [text(d.querySelector('span')), text(d.querySelector('b'))]);
    shown.forEach(([k, v]) => controls.forEach(([n, w]) => { if (w && digits(w) && digits(v) === digits(w) && (!k || n === k || n.startsWith(k + ' ') || k.startsWith(n) || /^(\d|[\u2212-])/.test(v) && n[0] === k[0])) T.N3.push(id + ': ' + k + ' ' + v); }));
    T.list.push(page + ' | ' + text(f.querySelector('.l-abb-t')) + ' | ' + shown.map(x => (x[0] || '(Satz)') + ' = ' + x[1]).join(' ; '));
    if (!ctl) continue;
    if (ctl.getAttribute('data-tafel')) { const py = await first(ctl), js = shown.filter(x => x[0]);
      if (py) { if (js.map(x => x[0]).join('|') !== py.map(x => x[0]).join('|')) T.N5.push(id + ': ' + js.map(x => x[0]).join('|') + ' <> ' + py.map(x => x[0]).join('|'));
        else js.forEach((x, i) => { if (digits(x[1]).replace(/\./g, ',') !== py[i][1]) T.N5.push(id + ' ' + x[0] + ': ' + x[1] + ' <> ' + py[i][1]); }); } }
    const place = () => [box(pic).top - box(f).top, box(ctl).top - box(f).top, box(pic).width], p0 = place(); let far = 0;
    for (const z of ctl.querySelectorAll('.l-rz')) { const r = z.querySelector('input[type=range]'), seg = [...z.querySelectorAll('.l-segb')];
      const go = seg.length ? seg.map((_, k) => () => z.querySelectorAll('.l-segb')[k].click()) : r ? [r.min, (+r.min + +r.max) / 2, r.max, r.defaultValue].map(v => () => { r.value = v; r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})); }) : [];
      for (const g of go) { g(); await sleep(70); place().forEach((x, i) => { far = Math.max(far, Math.abs(x - p0[i])); }); drawn(); } }
    if (far > 2) T.N4.push(id + ': ' + far.toFixed(1) + ' px');
  }
  return T; }"""

bad, n, order = {k: [] for k in ("N1", "N2", "N3", "N4", "N5", "N6")}, 0, []
for nb, size, page, pg in pages(NBS, SIZES):
    found = pg.evaluate(LOOK, page)
    n += len(found["list"])
    if size == "laptop":
        order += [nb + " | " + x for x in found["list"]]
    for k in bad:
        bad[k] += ["%s %s %s" % (nb, size, x) for x in dict.fromkeys(found[k])]
if "--list" in sys.argv:
    print("\n".join(order))
for k, x in bad.items():
    print("%s  %s  %d findings %s" % (k, "RED " if x or not n else "ok  ", len(x), x[:12]))
print("NUMBERS %s: %d tables at %d widths" % ("RED" if any(bad.values()) or not n else "OK", n, len(SIZES)))
sys.exit(1 if any(bad.values()) or not n else 0)
